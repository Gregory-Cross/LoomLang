import hashlib,json,resource,subprocess,tempfile,fcntl,time,pathlib,sys
from panel import panel,canonical
ROOT=pathlib.Path('../..');CAP=32*2**20+1
EXE={'old':ROOT/'workshop-base356/build/evaluator','new':ROOT/'q0378/index-combined5/build/evaluator','old-phase':ROOT/'q0378/timing-old/build/evaluator','new-phase':ROOT/'q0378/timing-index-combined5/build/evaluator'}
def lim():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def capture(arm,d,b,expected):
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e,(ROOT/'loom-workshop-r5/build.lock').open('rb') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);t=time.monotonic()
  try:r=subprocess.run([str(EXE[arm].resolve()),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=lim,timeout=5).returncode
  except subprocess.TimeoutExpired:r=None
  wall=time.monotonic()-t;o.seek(0);raw=o.read();e.seek(0);err=e.read()
 z={'arm':arm,'exit':r,'wall_s':round(wall,7),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'stderr':err.decode(errors='replace')[:400]}
 if r==0 and (not err or arm.endswith('-phase') and err.startswith(b'TIMING ')) and len(raw)<CAP:
  ev=[];p=None
  for l in raw.splitlines():
   a=json.loads(l)
   if a.get('kind')=='private-event':ev.append(a['event_debit'])
   elif a.get('kind')=='public-projection':p=a['projection']
  paid=[sum(x[i] for x in ev) for i in (0,1)]
  z.update(status='complete',paid=paid,expected_match=paid==expected,E=len(ev),result_chars=len(str(p.get('result'))) if p else None)
  if err.startswith(b'TIMING '):z['cpu']=list(map(float,err.split()[1:]))
 else:z['status']='stream-cap' if len(raw)>=CAP else 'timeout' if r==None else 'abnormal'
 return z
def main():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 for i,(f,n,d,expected) in enumerate(panel()):
  if len(sys.argv)>1 and i>=int(sys.argv[1]):break
  b=canonical(d);runs=[]
  for rep in range(4):
   for arm in (('old','new') if rep%2==0 else ('new','old')):
    z=capture(arm,d,b,expected);z['rep']=rep;z['warmup']=rep==0;runs.append(z)
  for arm in ('old-phase','new-phase'):runs.append(capture(arm,d,b,expected))
  complete=[z for z in runs if z['status']=='complete'];refs={z['sha256'] for z in complete}
  print(json.dumps({'family':f,'n':n,'expected':expected,'input_sha256':hashlib.sha256(b).hexdigest(),'input_bytes':len(b),'runs':runs,'whole_complete_equal':len(refs)==1 and len(complete)==len(runs)},separators=(',',':')),flush=True)
if __name__=='__main__':main()
