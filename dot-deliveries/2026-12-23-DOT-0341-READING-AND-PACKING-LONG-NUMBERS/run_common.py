from pathlib import Path
import resource,subprocess,time,tempfile,fcntl,hashlib,json,sys
WORK=Path(__file__).resolve().parent;ROOT=WORK.parents[1];LOCK=ROOT/'loom-workshop-r5/build.lock';BIN=WORK/'micro/bench'
MEM=1024**3;CAP=64*1024*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
def capture(args,data=None,timeout=4.8):
 start=time.monotonic();code=None;fault=None
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  try:
   r=subprocess.run(args,input=data,stdout=o,stderr=e,timeout=timeout,preexec_fn=limits);code=r.returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as ex:fault='launch-'+str(ex.errno)
  o.seek(0);e.seek(0);b=o.read(CAP+1);d=e.read(CAP+1)
  if len(b)>CAP or len(d)>CAP:fault='stream-cap'
  if code is not None and code<0 and not fault:fault='signal-'+str(-code)
  return dict(exit=code,capped=fault,wall_s=time.monotonic()-start),b,d
def groups(plan,deadline_s=4.3):
 seq=iter(plan);it=next(seq,None)
 while it is not None:
  if (WORK/'STOP_AFTER_GROUP').exists():raise SystemExit('checkpoint')
  with LOCK.open('ab') as l:
   fcntl.flock(l,fcntl.LOCK_EX);end=time.monotonic()+deadline_s
   while it is not None:
    yield it
    it=next(seq,None)
    if time.monotonic()>=end:break
  time.sleep(.015)
