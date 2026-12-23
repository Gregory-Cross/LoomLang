import sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path('workshop-base').resolve()))
from check import run_document,observation,lines
d=pathlib.Path(__file__).resolve().parent; out=d/'raw';out.mkdir()
exe=pathlib.Path('workshop-base/build/evaluator').resolve()
with (d/'baseline.jsonl').open('x') as f:
 for row in json.loads((d/'index.json').read_bytes()):
  b=(d/'starts'/(row['id']+'.json')).read_bytes()
  assert hashlib.sha256(b).hexdigest()==row['sha256']
  for observer in ('ordinary','linked-exact'):
   s,body,err=run_document(exe,b,observer)
   (out/(row['id']+'-'+observer+'.jsonl')).write_bytes(body)
   if err:(out/(row['id']+'-'+observer+'.stderr')).write_bytes(err)
   try: obs=observation(lines(body),s)
   except Exception as e:obs={'parse_error':str(e)}
   print(json.dumps(dict(id=row['id'],observer=observer,**s,observation=obs),ensure_ascii=False),file=f,flush=True)
