from app.config import settings
from app.storage import s3
from app.db import connect
import json,hashlib,collections,os
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from botocore.exceptions import ClientError
run=settings.run_id
assert run=='CWFB-MADI-RUN03'
with connect() as db:
    db.read_only=True
    def sel(sql): return db.execute(sql,(run,)).fetchall()
    a=sel("select * from accounts where run_id=%s")
    t=sel("select * from transfers where run_id=%s")
    ledger=sel("select l.* from ledger_entries l join transfers t using(transfer_id) where t.run_id=%s order by direction")
    files=sel("select f.*,j.status as jobstatus,j.attempts,j.worker_id from files f left join backup_jobs j using(file_id) where f.run_id=%s")
    print('servers',db.execute("select host,port from yb_servers() order by host").fetchall())
print('accounts / sum / min',len(a),sum(x['balance'] for x in a),min(x['balance'] for x in a))
print('transfers / keys / ledger',len(t),len({x['idempotency_key'] for x in t}),len(ledger))
print('files',collections.Counter((f['file_kind'],f['status'],f['jobstatus']) for f in files))
print('attempts',collections.Counter(f['attempts'] for f in files))
print('transfer states',collections.Counter(x['status'] for x in t))
print('distinct client keys for 1.00 load with UUIDs',len([x for x in t if x['amount']==1 and len(x['idempotency_key'])==36]))
acc={x['account_id']:x['balance'] for x in a}
start=acc.copy()
expected={}
for x in t:
    tid=x['transfer_id']
    pair=[l for l in ledger if l['transfer_id']==tid]
    assert [(l['account_id'],l['direction'],l['amount']) for l in pair]==[(x['to_account'],'CREDIT',x['amount']),(x['from_account'],'DEBIT',x['amount'])]
    start[x['to_account']]-=x['amount']
    start[x['from_account']]+=x['amount']
    r={k:str(x[k]) for k in ('run_id','transfer_id','from_account','to_account','amount')}
    r['ledger']=[{k:str(e[k]) for k in ('account_id','direction','amount')} for e in pair]
    expected[tid]=json.dumps(r,sort_keys=True,indent=2).encode()
print('implied starting balances',sorted(map(str,start.values())))
assert set(expected)=={f['transfer_id'] for f in files if f['file_kind']=='RECEIPT'}
def check(f):
    assert f['jobstatus']=='VERIFIED'
    def get(key):
        return s3.get_object(Bucket=settings.s3_bucket,Key=f[key+'_key'])['Body'].read()
    b=get('backup')
    assert len(b)==f['size_bytes'] and hashlib.sha256(b).hexdigest()==f['sha256']
    isreceipt=f['file_kind']=='RECEIPT'
    if isreceipt:
        assert b==expected[f['transfer_id']]
        assert f['original_key']==f"originals/{run}/receipts/{f['transfer_id']}.json"
    assert f['backup_key']==f"backups/{run}/{f['file_id']}/{f['original_name']}"
    if f['restored_key']: assert b==get('restored')
    try:
        assert b==get('original')
        original=True
    except ClientError as e:
        assert e.response['ResponseMetadata']['HTTPStatusCode']==404 and f['restored_key'] and not isreceipt
        original=False
    return ('receipt' if isreceipt else 'file',original,bool(f['restored_key']))
with ThreadPoolExecutor(max_workers=5) as pool: print('verified byte copies (type,original,restored)',collections.Counter(pool.map(check,files)))
print('All receipt payloads matched the payment and both entries. All file backup hashes matched.')

