"""Continuation covers every drawn program at least once per patch arm; skip judged observer pairs.
Use inherited 1GiB &64MiB OS limits, no child cap raise. One native at a time.
"""
import pathlib,sys,json,hashlib,tempfile,subprocess,resource,fcntl,time
Q=pathlib.Path(sys.argv[1]);LOCK=sys.argv[2];paths=sys.argv[3:]
names=['old','sites','defs','distinct','combined','scope','combined4','branches','combined5'];assert len(paths)==len(names)
CAP=64*1024*1024
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
covered={}
def refresh():
 for f,armnames in [('draw-runs.jsonl',names[:5]),('draw-lexical.jsonl',[names[0],*names[5:7]])]:
  p=Q/f
  for line in p.open():
   try:r=json.loads(line)
   except json.JSONDecodeError:continue # concurrently written final partial line; next refresh reads it
   if all(r['agree']):covered.setdefault((r['id'],r['observer']),set()).update(armnames)
refresh()
def capture(exe,key,o,b):
 t=time.monotonic()
 with tempfile.TemporaryFile()as a,tempfile.TemporaryFile()as e:
  rc=None;fault=None
  try:rc=subprocess.run([exe,key,o,'program-stdin',str(len(b))],input=b,stdout=a,stderr=e,timeout=12,close_fds=False).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  a.seek(0);x=a.read();e.seek(0);y=e.read()
 if len(x)>CAP or len(y)>CAP:fault='stream-cap'
 elif rc is not None and rc<0:fault='signal-'+str(-rc)
 return rc,x,y,fault,time.monotonic()-t
def summary(r):
 c,x,y,f,t=r;return dict(exit=c,stdout_bytes=len(x),sha=hashlib.sha256(x).hexdigest(),stderr_bytes=len(y),err_sha=hashlib.sha256(y).hexdigest(),fault=f,seconds=round(t,6),diagnostic=y.decode(errors='replace')[:1000])
count=0;slot=0;held=False
with open(LOCK,'ab')as l:
 try:
  for position,r in enumerate(map(json.loads,(Q/'draw/panel.jsonl').open())):
   if position%100==0:refresh()
   id=r['id'];a=covered.get((id,'ordinary'),set());b=covered.get((id,'linked-exact'),set())
   if set(names)<=a or set(names)<=b:continue
   o='ordinary' if len(a)>len(b) else 'linked-exact' if len(b)>len(a) else 'ordinary' if int(id[1:])%2==0 else 'linked-exact'
   need=set(names)-covered.get((id,o),set());need.add('old')
   if not held or time.monotonic()-slot>4:
    if held:fcntl.flock(l,fcntl.LOCK_UN);held=False;time.sleep(.01)
    fcntl.flock(l,fcntl.LOCK_EX);held=True;slot=time.monotonic()
   wire=r['wire'].encode();key='DOT0378/'+id;assert hashlib.sha256(wire).hexdigest()==r['sha256']
   vals={n:capture(e,key,o,wire)for n,e in zip(names,paths)if n in need};old=vals['old']
   agree={n:v[:4]==old[:4] and v[3] is None for n,v in vals.items()}
   print(json.dumps(dict(id=id,tag=r['tag'],observer=o,input_sha256=r['sha256'],agree=agree,arms={n:summary(v)for n,v in vals.items()})),flush=True)
 finally:
  if held:fcntl.flock(l,fcntl.LOCK_UN)
