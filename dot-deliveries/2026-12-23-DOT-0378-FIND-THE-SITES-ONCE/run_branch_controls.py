import pathlib,sys,subprocess,json,hashlib,resource,tempfile,time,fcntl
Q=pathlib.Path(sys.argv[1]);lock=sys.argv[2];exe=sys.argv[3:];assert len(exe)==3
CAP=64*1024*1024
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def capture(e,key,obs,b):
 t=time.monotonic()
 with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
  rc=None;fault=None
  try:rc=subprocess.run([e,key,obs,'program-stdin',str(len(b))],input=b,stdout=out,stderr=err,preexec_fn=limits,timeout=12).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as e:fault='launch-'+str(e.errno)
  out.seek(0);x=out.read();err.seek(0);y=err.read()
  if len(x)>CAP or len(y)>CAP:fault='stream-cap'
  elif rc is not None and rc<0:fault='signal-'+str(-rc)
  return (rc,x,y,fault,time.monotonic()-t)
def summary(x):
 rc,o,e,f,t=x
 return dict(exit=rc,stdout_bytes=len(o),sha=hashlib.sha256(o).hexdigest(),stderr_bytes=len(e),err_sha=hashlib.sha256(e).hexdigest(),diagnostic=e.decode(errors='replace')[:1000],fault=f,seconds=round(t,6))
done=0;begin=time.monotonic()
with open(lock,'ab') as l:
 for r in map(json.loads,(Q/'draw/branches.jsonl').open()):
  b=r['wire'].encode();assert hashlib.sha256(b).hexdigest()==r['sha256']
  for obs in ('ordinary','linked-exact'):
   with tempfile.TemporaryFile():pass
   if done%24==0:
    if done:fcntl.flock(l,fcntl.LOCK_UN);time.sleep(.015)
    fcntl.flock(l,fcntl.LOCK_EX)
   xs=[capture(e,'DOT0378/'+r['id'],obs,b)for e in exe]
   match=[x[:4]==xs[0][:4] and x[3] is None for x in xs]
   print(json.dumps(dict(id=r['id'],tag=r['tag'],observer=obs,input_sha256=r['sha256'],agree=match,arms=[summary(x)for x in xs]),ensure_ascii=False),flush=True);done+=1
 fcntl.flock(l,fcntl.LOCK_UN)
