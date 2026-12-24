"""Create shelf's one generic tuple-sum program and measure its two inputs using bound adapter."""
from replay import *
import importlib.util
folder=Q/'delivery/examples/14-long-loop-pairs';folder.mkdir(exist_ok=True)
sp=importlib.util.spec_from_file_location('shelf',Q/'inputs/examples/run.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
j,_=build(10,3,True); prog={k:j[k] for k in ('program','declarations','builtin_pool','pool')}
prog['pool']={k:v for k,v in prog['pool'].items() if k not in ('v','n')}
d=prog['program']['definitions']['d'];root=d['root'];args=d['sites'][root][2]
# replace literal length with a length primitive reading d.p
d['sites'][args[1]]=['length','counted'];d['sites']['counted']=['local','d.p']
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
write(folder/'program.json',prog);answers=[]
with open(Q.parent/'loom-workshop-r5/build.lock','a') as lock:
 for i,x in enumerate(([1]*10,[1]*40),1):
  inp={'data':x,'grant':{'W':10000000,'C':1000000}};name=f'input-{i}.json';write(folder/name,inp)
  doc,raw,claim=m.make_start(prog,'value',inp)
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:r=run(doc,len(x))
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
  # run() serializes same compact JSON as adapter? Check separately.
  print(json.dumps(r),flush=True);assert r['correct']
  answers.append({'input':name,'ending':{'result':len(x)},'paid':r['paid'],'sha256':hashlib.sha256((folder/name).read_bytes()).hexdigest()})
write(folder/'answers.json',answers)
cat=json.loads((Q/'inputs/examples/catalogue.json').read_text())
cat.append({'name':folder.name,'kind':'value','program_sha256':hashlib.sha256((folder/'program.json').read_bytes()).hexdigest(),'answers_sha256':hashlib.sha256((folder/'answers.json').read_bytes()).hexdigest()})
write(folder.parent/'catalogue.json',cat)
