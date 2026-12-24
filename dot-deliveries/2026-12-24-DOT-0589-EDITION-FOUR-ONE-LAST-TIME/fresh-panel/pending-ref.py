import importlib.util,json,hashlib,collections
from pathlib import Path
root=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rr',root/'ref-run.py');rr=importlib.util.module_from_spec(spec);spec.loader.exec_module(rr)
with (root/'pending-r2-ref.jsonl').open('w') as f:
 for i,b in enumerate((root/'pending-r2.jsonl').read_bytes().splitlines()):
  d=json.loads(b)
  for obs in ('ordinary','linked-exact'):
   r=rr.run(root/'ref-build/evaluator',b,obs,d['batch']+'/'+d['start'],collections.Counter())
   r.update(i=i,observer=obs,start_sha256=hashlib.sha256(b).hexdigest());f.write(json.dumps(r,separators=(',',':'))+'\n')
