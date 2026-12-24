"""Offline liveness: same initial clauses, delete explicitly unused derived duplicates only."""
import pathlib,json,sys,hashlib
from generate660 import D,start
W=pathlib.Path(sys.argv[1]);(W/'starts').mkdir(parents=True,exist_ok=True)
s=next(x for x in json.loads((D/'PRICE-CASES.json').read_text())if x['name']=='chain-8');m=len(s['initial']);ds=s['derived'];unused=16
padded=[[[1],[0]]for _ in range(unused)]+[[c,[j+(unused if j>=m else 0)for j in h]]for c,h in ds]
rows=[]
for name,derived in [('forget-padded',padded),('forget-pruned',ds)]:
 doc=start(name,s['n'],s['initial'],derived);raw=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode();(W/'starts'/f'{name}.json').write_bytes(raw);rows.append(dict(name=name,n=s['n'],initial=m,derived=len(derived),group='forget',expected='1',start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
(D/'FORGET-CASES.json').write_text(json.dumps([dict(name='forget-padded',n=s['n'],initial=s['initial'],derived=padded),dict(name='forget-pruned',n=s['n'],initial=s['initial'],derived=ds)],separators=(',',':'))+'\n');(D/'PLAN-forget.json').write_text(json.dumps(rows,indent=2)+'\n');(W/'PLAN.json').write_text(json.dumps(rows))
