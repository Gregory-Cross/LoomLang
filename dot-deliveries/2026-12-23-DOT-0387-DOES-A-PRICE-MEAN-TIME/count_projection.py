from measure import *
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
from panel import make
for n in [1,4,8,12]:
 d,w=make('dag',n);b=canonical(d)
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e,(ROOT/'loom-workshop-r5/build.lock').open('rb') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:r=subprocess.run([str(EXE['new'].resolve()),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=lim,timeout=5).returncode
  except subprocess.TimeoutExpired:r=None
  o.seek(0);raw=o.read();e.seek(0);err=e.read()
 q={'d':n,'exit':r,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'stderr':err.decode(errors='replace'),'predicted':4*2**n-3}
 if r==0 and not err:
  x=json.loads(raw.splitlines()[-1]);q['accesses']=len(x['private_projection_accesses']);q['result_chars']=len(x['projection']['result']);q['match']=q['accesses']==q['predicted']==q['result_chars']
 print(json.dumps(q),flush=True)
