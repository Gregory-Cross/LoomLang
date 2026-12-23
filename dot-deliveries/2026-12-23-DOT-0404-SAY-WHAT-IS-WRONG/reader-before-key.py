import pathlib,json,fcntl
from capture import capture,sha
p=pathlib.Path('q0404');r=pathlib.Path('q0404-reader')
with open('loom-workshop-r5/build.lock','a')as lk:
 fcntl.flock(lk,fcntl.LOCK_EX)
 for f in sorted(r.glob('*.json')):
  b=f.read_bytes();d=json.loads((r/'GOOD.json').read_bytes());key=d.get('fixture_key') or d['batch']+'/'+d['start']
  for o in ('ordinary','linked-exact'):
   for v,exe in [('old',p/'build/evaluator'),('joined',p/'joined/build/evaluator')]:
    a,x,y=capture(exe,[key,o,'program-stdin',str(len(b))],b,5);q=None
    if x:
     try:q=json.loads(x.splitlines()[-1])
     except ValueError:pass
    print(json.dumps(dict(id=f.stem,observer=o,arm=v,input_sha256=sha(b),**a,terminal=q),ensure_ascii=False))
