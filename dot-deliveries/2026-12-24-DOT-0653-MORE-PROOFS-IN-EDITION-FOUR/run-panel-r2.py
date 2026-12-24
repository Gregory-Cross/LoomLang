"""Run exact frozen public examples only and record aggregates."""
from pathlib import Path
import sys,subprocess,json,hashlib,resource,signal,fcntl,time,os,selectors,tempfile
w,d,lock,out=map(Path,sys.argv[1:5])
H=lambda b:hashlib.sha256(b).hexdigest()
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def alarm(*_):raise TimeoutError
signal.signal(signal.SIGALRM,alarm)
def run(b):
 doc=json.loads(b);h=hashlib.sha256();eh=hashlib.sha256();size=lines=es=events=0;paid=[0,0];buf=bytearray();last=None;why=None
 deadline=time.monotonic()+60
 with tempfile.TemporaryFile() as inp:
  inp.write(b);inp.seek(0)
  p=subprocess.Popen([str(w/'ref-build/evaluator'),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap,start_new_session=True)
  sl=selectors.DefaultSelector();sl.register(p.stdout,selectors.EVENT_READ,0);sl.register(p.stderr,selectors.EVENT_READ,1)
  while sl.get_map():
   rem=deadline-time.monotonic()
   if rem<=0:why='timeout';break
   for k,_ in sl.select(rem):
    z=os.read(k.fileobj.fileno(),65536)
    if not z:sl.unregister(k.fileobj);continue
    if k.data:eh.update(z);es+=len(z)
    else:
     h.update(z);size+=len(z);buf.extend(z)
     while (i:=buf.find(b'\n'))>=0:
      r=json.loads(buf[:i]);del buf[:i+1];lines+=1
      if r.get('kind')=='private-event':events+=1;paid=[a+b for a,b in zip(paid,r['event_debit'])]
      last=r
    if size>64<<20 or len(buf)>8<<20 or es>1<<20:why='stream/line/stderr cap';break
   if why:break
  sl.close();p.stdout.close();p.stderr.close()
  if why:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,deadline-time.monotonic()))
  except subprocess.TimeoutExpired:p.kill();p.wait();why='timeout'
 end='incomplete';value=None;axis=None
 if not why and not buf and p.returncode==0 and last:
  if last['kind']=='public-projection':
   z=last['projection']
   if 'result'in z:end='result';value=z['result']
   elif 'stop'in z:end='stop';axis=z['stop'].get('axis')
   elif 'failure'in z:end='failure'
  elif last['kind']=='pre-entry':end='pre-entry'
 return dict(ending=end,value=value,axis=axis,paid=paid,events=events,lines=lines,bytes=size,sha256=h.hexdigest(),stderr_bytes=es,stderr_sha=eh.hexdigest(),exit=p.returncode,reason=why)
with out.open('w') as f:
 for p in json.loads((d/'PANEL.json').read_text()):
  if p['code'] not in ('06','07') or p['arm']!='exact':continue
  b=(d/'starts'/(p['name']+'.json')).read_bytes();assert H(b)==p['sha256']
  with lock.open('rb') as l:
   try:signal.alarm(180);fcntl.flock(l,fcntl.LOCK_EX)
   except TimeoutError:print('deferred',p['name']);continue
   finally:signal.alarm(0)
   try:r=run(b)
   finally:fcntl.flock(l,fcntl.LOCK_UN)
  r['stdout_sha256']=r.pop('sha256');r.update(p);f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  print(p['name'],r['ending'],r['value'],r['paid'],r['reason'],flush=True)
