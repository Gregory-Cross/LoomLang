import importlib.util,hashlib,json,collections
from pathlib import Path
from supplement import named,raw
from fresh import enc,OBS
root=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rr',root/'ref-run.py');rr=importlib.util.module_from_spec(spec);spec.loader.exec_module(rr)
for name,items in [('hand',[(i,k,enc(d),d['batch']+'/'+d['start']) for i,k,d in named()]),('handraw',[(i,k,b,'dot589/raw') for i,k,b in raw()])]:
 counts=collections.Counter()
 with (root/(name+'-ref.jsonl')).open('w') as f:
  for i,k,b,key in items:
   for o in OBS:
    z=rr.run(root/'ref-build/evaluator',b,o,key,counts)
    z.update(i=i,kind=k,observer=o,start_sha256=hashlib.sha256(b).hexdigest())
    f.write(json.dumps(z,separators=(',',':'))+'\n')
 (root/(name+'-coverage.json')).write_text(json.dumps(counts,sort_keys=True,indent=2)+'\n')
