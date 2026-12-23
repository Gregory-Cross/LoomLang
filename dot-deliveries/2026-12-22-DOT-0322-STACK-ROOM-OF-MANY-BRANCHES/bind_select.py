"""Re-emit exact selection-only variant units and check byte binding."""
from pathlib import Path as P
import sys,json,hashlib,time
source,work,version=sys.argv[1:];source=P(source).resolve();work=P(work).resolve()
sys.path.insert(0,str(source/'compiler/m2/machine'))
import a1_bundle,a1_emit
def h(b):return hashlib.sha256(b).hexdigest()
panel=work/'panel-select';base=work/('emitted-'+version)
rows={r['design']:r for r in map(json.loads,(base/'EMIT.jsonl').read_text().splitlines())}
out=work/('SELECT-BIND-'+version+'.jsonl')
for r in json.loads((panel/'PREDICTIONS.json').read_text()):
 old=rows[r['design']];d=base/r['design'];row=dict(version=version,design=r['design'],offers=[])
 for spec in r['docs']:
  raw=(panel/spec['path']).read_bytes();assert h(raw)==spec['sha256']
  try:
   u,m=a1_bundle.bundle(raw,'production',None,0)
   same={n:h(b) for n,b in u.items()}==old['units']
   _,offer,b=a1_emit.prepare(raw,'linked-exact')
   assert same and b['subject']==old['subject'],'selection correction changed sized image or subject'
   path=P(spec['path']).stem+'-linked-exact.offer';(d/path).write_bytes(offer)
   row['offers'].append(dict(doc=spec['path'],observer='linked-exact',offer=path,sha256=h(offer),same_generated_units=True,subject=b['subject']))
  except Exception as e:row['offers'].append(dict(doc=spec['path'],observer='linked-exact',refusal=str(e)[:1000]))
 with out.open('a') as f:f.write(json.dumps(row,separators=(',',':'))+'\n')
