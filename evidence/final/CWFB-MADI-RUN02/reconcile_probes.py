"""Compare recorded client keys to YSQL output after each outage. Offline, stdlib only."""
import json
import re
from collections import Counter
from pathlib import Path

folder = Path(__file__).resolve().parent
for phase in ("one", "two"):
    rows = [json.loads(line) for line in (folder / f"{phase}-probe.jsonl").read_text(
        encoding="utf-8-sig").splitlines()]
    completed = [row for row in rows if "key" in row]
    by_key = {r["key"]: r for r in completed}
    posted = re.findall(r"^\s*(db-\S+)\s+\|\s+([a-f0-9-]+)", (folder / f"{phase}-committed.txt").read_text(
        encoding="utf-8-sig"), re.MULTILINE)
    assert len(by_key) == len(completed) == len(rows) // 2
    assert len(posted) == len(set(t for k,t in posted)) == len(dict(posted))
    assert by_key.keys() == dict(posted).keys()
    for key, tid in posted:
        result = by_key[key]
        if "http" in result:
            assert result["http"] == 201 and json.loads(result["body"])["transfer_id"] == tid
    print(phase, "client", dict(Counter(r.get("http",r.get("error")) for r in completed)),
          "unique SQL records", len(posted))
for phase in ("lease","one","control","two"):
    b,a = [json.loads((folder / f"{phase}_{stage}.jsonl").read_text(encoding="utf-8-sig"))
           for stage in ("before","after")]
    assert b["accounts"] == a["accounts"] and b["total"] == a["total"]
    assert not (a["invalid_ledger"] or a["no_receipt"] or a["unfinished"])
    print(phase, "before", b["total"], "after", a["total"], "ledger errors", len(a["invalid_ledger"]))
