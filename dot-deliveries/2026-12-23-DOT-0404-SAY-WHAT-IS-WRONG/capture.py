"""Serial bounded Linux capture (not installed evaluator)."""
import hashlib,subprocess,resource,tempfile,time,os
def sha(b):return hashlib.sha256(b).hexdigest()
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30))
 resource.setrlimit(resource.RLIMIT_FSIZE,(16*2**20,16*2**20))
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def capture(exe,args,b=None,timeout=30):
 t=time.monotonic();err=None
 with tempfile.TemporaryFile()as o,tempfile.TemporaryFile()as e:
  try:
   r=subprocess.run([str(exe),*args],input=b,stdout=o,stderr=e,timeout=timeout,preexec_fn=limits)
   rc=r.returncode
  except subprocess.TimeoutExpired:rc=None;err='timeout'
  except OSError as x:rc=None;err='launch-'+x.strerror
  o.seek(0);x=o.read();e.seek(0);y=e.read()
 if rc is not None and rc<0:err='signal-'+str(-rc)
 if len(x)>=16*2**20 or len(y)>=16*2**20:err='stream-limit'
 return dict(exit=rc,incomplete=err,seconds=round(time.monotonic()-t,6),stdout_bytes=len(x),stdout_sha256=sha(x),stderr_bytes=len(y),stderr_sha256=sha(y),stderr=y.decode('utf8','replace')[:1000]),x,y
