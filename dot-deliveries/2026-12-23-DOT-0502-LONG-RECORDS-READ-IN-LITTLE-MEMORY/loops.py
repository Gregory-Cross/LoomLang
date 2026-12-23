import json,sys,pathlib,subprocess,resource,fcntl,tempfile,time,importlib.util
from reader import Reader
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
q=pathlib.Path(sys.argv[1]).resolve()
s=importlib.util.spec_from_file_location('suite',q/'inputs/compiler/m2/editions/E3/tests/run.py');suite=importlib.util.module_from_spec(s);s.loader.exec_module(suite)
p=q/'inputs/compiler/m2/editions/E3/tests/documents/a-jump-that-swaps-its-arguments.json'
for arity in (1,2,3):
 for n in (1000,30000,300000):
  j=json.loads(p.read_text());j['grant']={'W':n,'C':99};j['selection']=['d','x',1]
  ds=j['program']['definitions'];args=['q'+str(i) for i in range(arity)];sites=['a'+str(i) for i in range(arity)]
  ds['d']={'parameters':['p'],'root':'x','sites':{'x':['call','f',sites],**{s:['local','d.p'] for s in sites}}}
  ds['f']={'parameters':args,'root':'x','sites':{'x':['call','f',sites],**{s:['local','f.'+a] for s,a in zip(sites,args)}}}
  raw=json.dumps(j,separators=(',',':')).encode();key=suite.key_of(raw);t=time.monotonic()
  with open(q.parent/'loom-workshop-r5/build.lock','a') as lock,tempfile.TemporaryFile() as stdin,tempfile.TemporaryFile() as err:
   fcntl.flock(lock,fcntl.LOCK_EX);stdin.write(raw);stdin.seek(0)
   child=subprocess.Popen([str(q/'build/evaluator'),key,'ordinary','program-stdin',str(len(raw))],stdin=stdin,stdout=subprocess.PIPE,stderr=err,cwd='/',env={})
   import threading
   timer=threading.Timer(100,child.kill);timer.start()
   try:
    r=Reader().run(child.stdout);child.stdout.close();code=child.wait(timeout=10)
   finally:timer.cancel()
   print(json.dumps(dict(arity=arity,work=n,exit=code,wall=time.monotonic()-t,reader=r)),flush=True)
