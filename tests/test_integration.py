import hashlib
import os
import time
import uuid
 
import boto3
import httpx
import pytest
 
BASE = os.getenv("API_URL", "http://localhost:8000")
TOKEN = os.environ["ADMIN_TOKEN"]
RUN_ID = os.environ["RUN_ID"]
BUCKET = os.environ["S3_BUCKET"]
HEADERS = {"X-Admin-Token": TOKEN}
client = httpx.Client(base_url=BASE, timeout=30)
s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("S3_ENDPOINT_URL") or "http://localhost:9000",
)
 
def account(name, balance):
    response = client.post("/accounts", json={"owner_name": f"{name}-{uuid.uuid4()}",
        "initial_balance": str(balance)}, headers=HEADERS)
    assert response.status_code == 201, response.text
    return response.json()["account_id"]
 
def transfer(sender, receiver, amount, key=None):
    return client.post("/transfers", json={"from_account": sender, "to_account": receiver,
        "amount": str(amount)}, headers={**HEADERS, "Idempotency-Key": key or str(uuid.uuid4())})
 
def wait_file(file_id, wanted, seconds=45):
    deadline = time.time() + seconds
    while time.time() < deadline:
        response = client.get(f"/files/{file_id}")
        if response.status_code == 200 and response.json()["file"]["status"] in wanted:
            return response.json()
        time.sleep(1)
    pytest.fail(f"File {file_id} did not reach {wanted}")
 
@pytest.fixture(scope="module")
def wallet():
    return account("sender", 1000), account("receiver", 50)
 
def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["run_id"] == RUN_ID
 
def test_initial_balance_precision():
    name = f"precision-{uuid.uuid4()}"
    invalid = client.post("/accounts", headers=HEADERS,
                          json={"owner_name": name, "initial_balance": "1.005"})
    assert invalid.status_code == 422, invalid.text
    valid = client.post("/accounts", headers=HEADERS,
                        json={"owner_name": name, "initial_balance": "1.01"})
    assert valid.status_code == 201, valid.text
    rows = [r for r in client.get("/accounts").json() if r["owner_name"] == name]
    assert len(rows) == 1 and rows[0]["account_id"] == valid.json()["account_id"]
    assert valid.json()["balance"] == rows[0]["balance"] == "1.01"


def test_wallet_transfer_and_idempotency():
    sender, receiver = account("retry", 1000), account("payee", 50)
    key = f"test-{uuid.uuid4()}"
    first = transfer(sender, receiver, 25, key)
    second = transfer(sender, receiver, 25, key)
    assert first.status_code == 201 and second.status_code == 200
    assert first.json()["transfer_id"] == second.json()["transfer_id"]
    assert first.json()["receipt"]["file_id"] == second.json()["receipt"]["file_id"]
    changed = transfer(sender, receiver, 24, key)
    assert changed.status_code == 409
    rows = client.get("/accounts").json()
    balances = {row["account_id"]: row["balance"] for row in rows}
    assert (balances[sender], balances[receiver]) == ("975.00", "75.00")
 
def test_two_ledger_entries(wallet):
    sender, receiver = wallet
    result = transfer(sender, receiver, 5).json()
    entries = client.get(f"/ledger/{result['transfer_id']}").json()
    assert len(entries) == 2
    assert {e["direction"] for e in entries} == {"DEBIT", "CREDIT"}
 
def test_insufficient_balance(wallet):
    sender, receiver = wallet
    poor = account("poor", 10)
    response = transfer(poor, receiver, 11)
    assert response.status_code == 409
 
def test_receipt_is_backed_up(wallet):
    sender, receiver = wallet
    result = transfer(sender, receiver, 3).json()
    file_id = result["receipt"]["file_id"]
    details = wait_file(file_id, {"BACKED_UP"})
    assert details["file"]["file_kind"] == "RECEIPT"
    assert details["backup_job"]["status"] == "VERIFIED"
 
def test_upload_backup_loss_and_restore():
    content = f"original evidence for {RUN_ID} {uuid.uuid4()}".encode()
    response = client.post(f"/files?owner_name=pytest", files={"file": ("evidence.txt", content)},
                           headers=HEADERS)
    assert response.status_code == 201, response.text
    file_id = response.json()["file_id"]
    wait_file(file_id, {"BACKED_UP"})
    listing = s3.list_objects_v2(Bucket=BUCKET, Prefix=f"originals/{RUN_ID}/{file_id}/")
    original_key = listing["Contents"][0]["Key"]
    s3.delete_object(Bucket=BUCKET, Key=original_key)
    missing = client.get(f"/files/{file_id}/download/original")
    assert missing.status_code == 404, missing.text
    assert missing.json()["detail"] == "original object not found"
    backup = client.get(f"/files/{file_id}/download/backup")
    assert backup.status_code == 200 and backup.content == content
    restored = client.post(f"/files/{file_id}/restore", headers=HEADERS)
    assert restored.status_code == 200, restored.text
    downloaded = client.get(f"/files/{file_id}/download/restored")
    assert downloaded.status_code == 200
    assert client.get(f"/files/{file_id}/download/original").status_code == 404
    assert downloaded.content == content
    assert hashlib.sha256(downloaded.content).hexdigest() == response.json()["sha256"]
