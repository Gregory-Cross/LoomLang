from pathlib import Path
import json,hashlib,collections
from checker import check
rows=[]
for line in Path('EXPECTATIONS.sha256').read_text().splitlines():
 h,f=line.split();b=Path(f).read_bytes();assert hashlib.sha256(b).hexdigest()==h
 rows.extend(json.loads(x) for x in b.splitlines())
assert len(rows)<=512 and len({x['name'] for x in rows})==len(rows)
results=[];fails=[]
for r in rows:
 expected=r['expected'];got=list(check(bytes.fromhex(r['bad_hex']),r['observer'],r['frame']))
 healthy=list(check(bytes.fromhex(r['healthy_hex']),r['observer'],r['frame']))
 a=got==expected and healthy==r['healthy_expected']
 if not a:fails.append([r['name'],expected,got,healthy])
 results.append(dict(name=r['name'],source=r['source'],expected=expected,observed=got,healthy=healthy,agree=a))
summary=dict(pairs=len(rows),observed=dict(collections.Counter(x['observed'][0] for x in results)),healthy_admitted=sum(x['healthy']==['admitted',[]] for x in results),mismatches=fails)
Path('RESULTS.json').write_text(json.dumps(summary,indent=2)+'\n')
Path('ANSWERS.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in results))
print(json.dumps(summary,indent=2))
if fails:raise SystemExit(1)
