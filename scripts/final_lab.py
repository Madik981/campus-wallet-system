"""Local final lab checks. Run inside the api container with python -m scripts.final_lab."""
import argparse
import hashlib
import json
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from threading import Barrier

import httpx
from botocore.exceptions import ClientError

from app.config import settings
from app.db import connect
from app.storage import s3

run = settings.run_id
bucket = settings.s3_bucket
client = httpx.Client(base_url="http://127.0.0.1:8000", timeout=30, trust_env=False)


def emit(**fields):
    print(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(), run_id=run, **fields),
                     default=str, ensure_ascii=True), flush=True)


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def account(name, balance):
    response = client.post("/accounts", headers={"X-Admin-Token": settings.admin_token},
                           json={"owner_name": name, "initial_balance": balance})
    response.raise_for_status()
    return response.json()["account_id"]


def pay(sender, receiver, amount, key, timeout=30):
    return client.post("/transfers", timeout=timeout,
                       headers={"X-Admin-Token": settings.admin_token, "Idempotency-Key": key},
                       json={"from_account": sender, "to_account": receiver, "amount": amount})


def balances(*ids):
    rows = client.get("/accounts").raise_for_status().json()
    values = {r["account_id"]: r["balance"] for r in rows}
    return [values[i] for i in ids]


def wallet():
    suffix = uuid.uuid4().hex[:10]
    sender = account("Madi-" + suffix, "1000.00")
    receiver = account("Bob-" + suffix, "100.00")
    key = f"pay-{run}-{suffix}"
    before = balances(sender, receiver)
    first = pay(sender, receiver, "25.00", key)
    first.raise_for_status()
    t = first.json()
    tid = t["transfer_id"]
    after = balances(sender, receiver)
    again = pay(sender, receiver, "25.00", key)
    again.raise_for_status()
    final = balances(sender, receiver)
    ledger = client.get(f"/ledger/{tid}").raise_for_status().json()
    emit(first=t, first_http=first.status_code, retry_http=again.status_code,
         retry_id=again.json()["transfer_id"], before=before, after=after, after_retry=final,
         ledger=ledger)
    require((first.status_code, again.status_code) == (201, 200), "Expected 201 then 200")
    require(again.json()["transfer_id"] == tid and before == ["1000.00", "100.00"]
            and after == final == ["975.00", "125.00"], "Retry or balances")
    require(len(ledger) == 2 and {(e["direction"], e["account_id"], e["amount"]) for e in ledger}
            == {("DEBIT", sender, "25.00"), ("CREDIT", receiver, "25.00")}, "Ledger")


def race(same_key=False):
    suffix = uuid.uuid4().hex[:10]
    sender = account("Poor-" + suffix, "100.00")
    receivers = [account(f"R{i}-{suffix}", "0.00") for i in range(2)]
    keys = [f"race-{i}-{run}-{suffix}" for i in range(2)]
    if same_key:
        keys[1] = keys[0]
    barrier = Barrier(2, timeout=10)

    def send(i):
        barrier.wait()
        started = datetime.now(timezone.utc).isoformat()
        response = pay(sender, receivers[0 if same_key else i], "80.00", keys[i])
        return dict(start=started, key=keys[i], http=response.status_code, body=response.text)

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(send, range(2)))
    final = balances(sender, *receivers)
    with connect() as conn:
        count = conn.execute("SELECT count(*) AS n FROM transfers WHERE run_id=%s "
                             "AND from_account=%s", (run, sender)).fetchone()["n"]
    emit(sender=sender, receivers=receivers, results=results, balances=final, posted=count)
    if same_key:
        require(sorted(r["http"] for r in results) == [200, 201]
                and len({json.loads(r["body"])["transfer_id"] for r in results}) == 1
                and count == 1 and final == ["20.00", "80.00", "0.00"], "Concurrent replay failed")
        return
    require(sorted(r["http"] for r in results) == [201, 409]
            and any("Insufficient balance" in r["body"] for r in results)
            and count == 1 and final[0] == "20.00" and sorted(final[1:]) == ["0.00", "80.00"],
            "Last-balance race failed")


def verified(fid):
    for _ in range(90):
        details = client.get(f"/files/{fid}").raise_for_status().json()
        job = details["backup_job"] or {}
        if job.get("status") == "VERIFIED":
            require(details["file"]["status"] in ("BACKED_UP", "RESTORED"), "File status")
            emit(**details)
            return details["file"]
        require(job.get("status") != "FAILED", str(job))
        time.sleep(1)
    raise TimeoutError(fid)


def copies(fid, original_key, expected, lose=False, upload_response=None):
    record = verified(fid)
    prefix = f"/files/{fid}"
    backup_key = f"backups/{run}/{fid}/{record['original_name']}"
    hashes = {}
    for kind, key in [("original", original_key), ("backup", backup_key)]:
        content = client.get(f"{prefix}/download/{kind}").raise_for_status().content
        direct = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
        hashes[kind] = hashlib.sha256(direct).hexdigest()
        require(content == direct == expected and hashes[kind] == record["sha256"], kind)
    emit(file_id=fid, original_key=original_key, backup_key=backup_key, hashes=hashes)
    if lose:
        require(record["file_kind"] == "UPLOAD" and original_key == f"originals/{run}/{fid}/lab.txt",
                "Only the fresh lab upload may be deleted")
        s3.delete_object(Bucket=bucket, Key=original_key)
        try:
            s3.head_object(Bucket=bucket, Key=original_key)
        except ClientError as exc:
            require(exc.response["ResponseMetadata"]["HTTPStatusCode"] == 404, "Expected 404")
        else:
            raise RuntimeError("Original still exists")
        s3.head_object(Bucket=bucket, Key=backup_key)
        missing = client.get(f"{prefix}/download/original")
        require(missing.status_code == 404, "API must return 404 for the missing original")
        emit(missing_original=original_key, http=404, api_http=missing.status_code, backup_present=True)
    restored = client.post(f"{prefix}/restore", headers={"X-Admin-Token": settings.admin_token})
    info = restored.raise_for_status().json()
    data = client.get(f"{prefix}/download/restored").raise_for_status().content
    hashes["restored"] = hashlib.sha256(data).hexdigest()
    require(info["status"] == "RESTORED" and data == expected
            and hashes["restored"] == info["sha256"] == record["sha256"], "Restore")
    emit(file_id=fid, status=info["status"], hashes=hashes, identical_bytes=True,
         restore=info, upload=upload_response)


def upload():
    data = f"Campus Wallet {run} {uuid.uuid4()}".encode()
    result = client.post("/files?owner_name=Madi", files={"file": ("lab.txt", data)},
                         headers={"X-Admin-Token": settings.admin_token}).raise_for_status().json()
    fid = result["file_id"]
    require(result["sha256"] == hashlib.sha256(data).hexdigest(), "Upload checksum")
    copies(fid, f"originals/{run}/{fid}/lab.txt", data, lose=True, upload_response=result)


def receipt(tid):
    t = client.get(f"/transfers/{tid}").raise_for_status().json()
    require(t["run_id"] == run, "Wrong run")
    entries = client.get(f"/ledger/{tid}").raise_for_status().json()
    receipt_data = {k: t[k] for k in ("run_id", "transfer_id", "from_account", "to_account", "amount")}
    receipt_data["ledger"] = [{k: e[k] for k in ("account_id", "direction", "amount")}
                              for e in sorted(entries, key=lambda row: row["direction"])]
    expected = json.dumps(receipt_data, sort_keys=True, indent=2).encode()
    fid = t["receipt"]["file_id"]
    copies(fid, f"originals/{run}/receipts/{tid}.json", expected)
    t = client.get(f"/transfers/{tid}").raise_for_status().json()
    require(t["status"] == "RECEIPT_READY" and len(entries) == 2, "Receipt state")
    actual = client.get(f"/files/{fid}/download/original").raise_for_status().json()
    emit(status=t["status"], receipt=actual)


def probe(sender, receiver, count):
    for _ in range(count):
        key = f"db-{run}-{uuid.uuid4().hex}"
        start = time.monotonic()
        emit(start_write=key)
        try:
            r = pay(sender, receiver, "1.00", key, timeout=6)
            result = dict(http=r.status_code, body=r.text)
        except httpx.HTTPError as exc:
            result = dict(error=type(exc).__name__, outcome="unknown")
        emit(key=key, ms=round((time.monotonic()-start)*1000, 1), **result)
        time.sleep(0.5)


def audit():
    with connect() as conn:
        totals = conn.execute("""
            SELECT count(*) AS accounts, sum(balance) AS total, min(balance) AS minimum
            FROM accounts WHERE run_id=%s""", (run,)).fetchone()
        bad = conn.execute("""
            SELECT t.transfer_id, count(l.entry_id) AS entries
            FROM transfers t LEFT JOIN ledger_entries l USING (transfer_id)
            WHERE t.run_id=%s
            GROUP BY t.transfer_id, t.from_account, t.to_account, t.amount
            HAVING count(l.entry_id)<>2
              OR count(*) FILTER (WHERE l.direction='DEBIT' AND l.amount=t.amount
                                  AND l.account_id=t.from_account)<>1
              OR count(*) FILTER (WHERE l.direction='CREDIT' AND l.amount=t.amount
                                  AND l.account_id=t.to_account)<>1
              OR sum(CASE WHEN l.direction='DEBIT' THEN l.amount ELSE -l.amount END)<>0
            """, (run,)).fetchall()
        pending = conn.execute("""
            SELECT count(*) AS unfinished FROM files f LEFT JOIN backup_jobs j USING(file_id)
            WHERE f.run_id=%s AND j.status IS DISTINCT FROM 'VERIFIED'""", (run,)).fetchone()
        missing = conn.execute("""
            SELECT count(*) AS no_receipt FROM transfers t LEFT JOIN files f USING(transfer_id)
            WHERE t.run_id=%s AND f.file_id IS NULL""", (run,)).fetchone()
    emit(**totals, invalid_ledger=bad, **pending, **missing)
    require(not bad and (totals["minimum"] or 0) >= 0 and not missing["no_receipt"], "Audit")


def main():
    parser = argparse.ArgumentParser()
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("wallet", "race", "retry-race", "file", "audit"):
        actions.add_parser(name)
    actions.add_parser("receipt").add_argument("tid", type=uuid.UUID)
    p = actions.add_parser("probe")
    p.add_argument("sender", type=uuid.UUID)
    p.add_argument("receiver", type=uuid.UUID)
    p.add_argument("count", type=int, choices=range(1, 121), metavar="1..120")
    args = parser.parse_args()
    if args.action == "probe":
        probe(str(args.sender), str(args.receiver), args.count)
    elif args.action == "receipt":
        receipt(str(args.tid))
    else:
        {"wallet": wallet, "race": race, "retry-race": lambda: race(True),
         "file": upload, "audit": audit}[args.action]()


if __name__ == "__main__":
    main()
