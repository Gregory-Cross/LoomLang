import json,hashlib,pathlib,resource,subprocess,tempfile,fcntl,time,sys,errno
from generate import make
EXE=pathlib.Path('../../workshop-base356/build/evaluator').resolve();LOCK=pathlib.Path('../../loom-workshop-r5/build.lock');CAP=32*2**20+1
assert hashlib.sha256(EXE.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def trial(f,n):
 d,b,w,v=make(f,n);z={'family':f,'n':n,'input_bytes':len(b),'input_sha256':hashlib.sha256(b).hexdigest(),'expected':w}
 # never print giant expected tuple; store digest if needed
 z['expected_result_sha']=hashlib.sha256(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
 argv=[str(EXE),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))]
 if f=='commandline':argv=[str(EXE),d['batch']+'/'+d['start'],'ordinary','program',b.hex()]
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e,LOCK.open('rb') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);t=time.monotonic();rc=None;fault=None
  try:rc=subprocess.run(argv,input=b if f!='commandline' else None,stdout=o,stderr=e,preexec_fn=limit,timeout=60).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as e1:fault='exec-argument-limit' if e1.errno==errno.E2BIG else 'exec-error';z['exec_errno']=e1.errno
  wall=time.monotonic()-t;o.seek(0);raw=o.read();e.seek(0);err=e.read()
 z.update(exit=rc,wall_s=round(wall,6),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),stderr_bytes=len(err),stderr=err.decode(errors='replace')[:1000],LF=raw.endswith(b'\n'))
 if len(raw)>=CAP or len(err)>=CAP:fault='stream-cap'
 if fault:
  z['status']=fault
 elif rc==0 and not err and raw.endswith(b'\n'):
  paid=[0,0];E=0;projection=None;report=None;last=None
  try:
   for line in raw.splitlines():
    a=json.loads(line);last=a.get('kind')
    if last=='private-event':
     E+=int(a.get('terminal',{}).get('commit') is not None);q=a['event_debit'];paid=[paid[k]+q[k] for k in (0,1)]
    if last=='public-projection':projection=a['projection']
    if last in ('pre-entry-report','preentry-report'):report=a
   z.update(paid=paid,commits=E,last_kind=last,projection=projection is not None)
   if projection is not None:
    got=projection.get('result');stop=projection.get('stop')
    z['got_sha']=hashlib.sha256(json.dumps(got,ensure_ascii=False,separators=(',',':')).encode()).hexdigest();z['result_preview']=str(got)[:100];z['stop']=stop
    ok=paid==w and (got==v if v!='work-stop' else stop is not None and stop.get('axis')=='work')
    z['status']='match' if ok else 'difference'
   else:z['status']='complete-preentry' if report or last else 'missing-projection'
  except (ValueError,TypeError,KeyError) as e1:z.update(status='parse-error',error=str(e1))
 elif rc==2:z['status']='tool-error'
 elif rc==3:z['status']='delivery-error'
 elif rc==4:z['status']='storage-error'
 elif rc is not None:z['status']='abnormal'
 else:z['status']='incomplete'
 # For every prefix, inspect final line kind without treating it as a complete witness.
 if raw and 'last_kind' not in z:
  try:z['last_complete_kind']=json.loads((raw.splitlines()[-1] if raw.endswith(b'\n') else raw.splitlines()[-2])).get('kind')
  except (IndexError,ValueError,AttributeError):pass
 return z
def emit(z):print(json.dumps(z,ensure_ascii=False,separators=(',',':')),flush=True)
def main():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 mode=sys.argv[1] if len(sys.argv)>1 else 'named'
 if mode=='named':
  for f,ns in [('doc-bytes',[1024,8000000,8000001]),('json-depth',[64,65]),('commandline',[65535,65536]),('offered-walk',[100000,100001]),('reserved-grounds',[100000,100001]),('reserved-fresh',[100000,100001])]:
   for n in ns:emit(trial(f,n))
 elif mode in ('sweep','coarse'):
  fam=sys.argv[2:] or ['definitions','places','nesting','parameters','rules','branches','tuple','waiting','pool','run','names']
  for f in fam:
   levels=[16,1024,16384,65536,262144,1048576] if f=='names' else [16,64,256,1024,4096,16384,65536]
   lo=0;hi=None
   for n in levels:
    z=trial(f,n);emit(z)
    if z['status']=='match':lo=n
    else:hi=n;break
   if mode=='sweep' and hi is not None and lo and hi-lo>1:
    for _ in range(8):
     if hi-lo<=1:break
     n=(hi+lo)//2;z=trial(f,n);emit(z)
     if z['status']=='match':lo=n
     else:hi=n
   emit({'family':f,'summary':True,'last_success':lo,'first_failure':hi,'adjacent':hi is not None and hi-lo==1})
 else:
  for a in sys.argv[2:]:
   f,n=a.split(':');emit(trial(f,int(n)))
if __name__=='__main__':main()
