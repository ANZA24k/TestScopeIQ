import hashlib,json,sys
from pathlib import Path
canon=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True)
digest=lambda v:hashlib.sha256(canon(v).encode()).hexdigest()
events=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else 'evidence/events-live.json').read_text())
prev='0'*64
for i,event in enumerate(events,1):
 e=dict(event);h=e.pop('event_hash')
 assert e['sequence']==i and e['previous_hash']==prev and digest(e)==h
 if e['kind']=='ASSESS':assert digest(e['data']['result'])==e['data']['decision_hash']
 prev=h
print(f'Verified {len(events)} linked events; head={prev}')
