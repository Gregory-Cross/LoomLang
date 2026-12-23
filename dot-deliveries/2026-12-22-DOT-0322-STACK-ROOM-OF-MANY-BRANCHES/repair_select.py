from pathlib import Path as P
import sys,json,hashlib
from generate import enc
work=P(sys.argv[1]);out=work/'panel-select';out.mkdir(exist_ok=True);rows=[]
for panel in (work/'panel',work/'panel-r1'):
 for r in json.loads((panel/'PREDICTIONS.json').read_text()):
  if r['family']=='calls':continue
  docs=[]
  for spec in r['docs']:
   raw=(panel/spec['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==spec['sha256']
   d=json.loads(raw);d['start']+='-entry';d['selection']=['d','entry',1]
   b=enc(d);fn=d['start']+'.json';(out/fn).write_bytes(b);docs.append(dict(path=fn,sha256=hashlib.sha256(b).hexdigest(),branch=spec['branch'],observers=['linked-exact']))
  rows.append(dict(design=r['design'],family=r['family'],size=r['size'],docs=docs))
(out/'PREDICTIONS.json').write_text(json.dumps(rows,indent=2)+'\n')
print(len(rows),'designs',sum(len(r['docs']) for r in rows),'supplemental linked-exact documents')
