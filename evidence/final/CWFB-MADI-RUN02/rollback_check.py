"""Run via docker compose exec -T api python - < rollback_check.py (bash).
Inject an exception in this isolated process after the receipt INSERT, before COMMIT.
"""
import uuid
from unittest.mock import patch

import psycopg
from fastapi import Response

from app.config import settings
from app.db import connect
from app.main import TransferIn, transfer


class InjectedError(RuntimeError):
    pass


def snapshot():
    with connect() as conn:
        rows = conn.execute("SELECT account_id, balance FROM accounts WHERE run_id=%s "
                            "ORDER BY account_id", (settings.run_id,)).fetchall()
        return {row["account_id"]: row["balance"] for row in rows}


original = psycopg.Cursor.execute
ids = []


def interrupt(cur, query, params=None, **kwargs):
    result = original(cur, query, params, **kwargs)
    if isinstance(query, str) and query.startswith("INSERT INTO files("):
        ids.append(params[-1])
        raise InjectedError("receipt inserted, commit not reached")
    return result


before = snapshot()
sender = max(before, key=before.get)
recipient = next(a for a in before if a != sender)
body = TransferIn(from_account=sender, to_account=recipient, amount="1.00")
key = "rollback-" + uuid.uuid4().hex
print("RUN_ID", settings.run_id, "key", key)
try:
    with patch.object(psycopg.Cursor, "execute", interrupt):
        transfer(body, Response(), key, settings.admin_token)
except InjectedError as exc:
    print("Injected exception:", exc)
assert len(ids) == 1
assert snapshot() == before
print("All balances unchanged:", len(before), "accounts. Attempted transfer", ids[0])
with connect() as conn:
    for table in ("transfers", "ledger_entries", "files"):
        rows = conn.execute(f"SELECT count(*) AS n FROM {table} WHERE transfer_id=%s",
                            (ids[0],)).fetchone()["n"]
        print(table, rows)
        assert rows == 0
print("ROLLBACK PASSED")
