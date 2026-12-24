"""Ordinary E4 mathematical refutation output summary, bounded execution, no raw records."""
import pathlib,json,resource,hashlib,subprocess,time,fcntl,signal,sys,selectors,os,tempfile
W,REF,LOCK,OUT=map(pathlib.Path,sys.argv[1:5]);group=sys.argv[5]
assert hashlib.sha256(REF.read_bytes()).hexdigest()=='72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8'
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def alarm(*_):raise TimeoutError('shared lock timeout')
signal.signal(signal.SIGALRM,alarm)
def run(raw):
 d=json.loads(raw);h=hashlib.sha256();eh=hashlib.sha256();buf=bytearray();nbytes=stderr=lines=events=0;paid=None;result=None;err=bytearray();end=None;why=None;t=time.monotonic();deadline=t+60
 with tempfile.TemporaryFile()as inp:
  inp.write(raw);inp.seek(0);p=subprocess.Popen([str(REF),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap,start_new_session=True)
  sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,0);sel.register(p.stderr,selectors.EVENT_READ,1)
  while sel.get_map():
   rem=deadline-time.monotonic()
   if rem<=0:why='timeout';break
   for k,_ in sel.select(rem):
    z=os.read(k.fileobj.fileno(),min(65536,(1<<20)+1-stderr if k.data else (512<<20)+1-nbytes))
    if not z:sel.unregister(k.fileobj);continue
    if k.data:
     stderr+=len(z);eh.update(z);err.extend(z[:max(0,4096-len(err))])
     if stderr>1<<20:why='stderr cap';break
    else:
     nbytes+=len(z);h.update(z);buf.extend(z)
     while (i:=buf.find(b'\n'))>=0:
      ln=bytes(buf[:i]);del buf[:i+1];lines+=1
      try:r=json.loads(ln)
      except ValueError:why='record parse';break
      if r.get('kind')=='private-event':events+=1
      if 'committed_pair'in r:paid=r['committed_pair']
      if r.get('kind')=='public-projection':
       pr=r['projection'];end='result' if 'result'in pr else 'stop' if 'stop'in pr else 'failure';result=pr.get('result')
      elif r.get('kind')=='pre-entry':end='pre-entry'
     if why:break
     if nbytes>512<<20:why='stream cap';break
     if len(buf)>8<<20:why='line cap';break
   if why:break
  sel.close();p.stdout.close();p.stderr.close()
  if why:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
  try:rc=p.wait(timeout=max(.01,deadline-time.monotonic()))
  except subprocess.TimeoutExpired:
   why=why or 'timeout';os.killpg(p.pid,signal.SIGKILL);rc=p.wait()
 complete=not why and not buf and rc==0 and end=='result'
 diagnostic = next((label for label,parts in [("stack overflow",[b"Stack overflow",b"Stack_overflow"]),("out of memory",[b"Out_of_memory",b"out of memory"]),("input/parse tool error",[b"tool error",b"parse error",b"invalid input"])] if any(p in err for p in parts)),"none" if not stderr else "other hashed diagnostic")
 return dict(diagnostic_class=diagnostic,complete=complete,ending=end if complete else ('incomplete' if why else end or 'abort'),result=result if complete else None,paid=paid,events=events,lines=lines,bytes=nbytes,sha256=h.hexdigest(),stderr_bytes=stderr,stderr_sha256=eh.hexdigest(),seconds=round(time.monotonic()-t,6),exit=rc,reason=why)
with OUT.open('w')as f:
 for r in json.loads((W/'PLAN.json').read_text()):
  if r['group']!=group:continue
  raw=(W/'starts'/f'{r["name"]}.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==r['start_sha']
  with LOCK.open('rb')as l:
   try:signal.alarm(180);fcntl.flock(l,fcntl.LOCK_EX)
   except TimeoutError:print('deferred',r['name'],flush=True);continue
   finally:signal.alarm(0)
   try:x=run(raw)
   finally:fcntl.flock(l,fcntl.LOCK_UN)
  x['match']=x['complete'] and str(x['result'])==r['expected'];x.update(r);f.write(json.dumps(x,separators=(',',':'))+'\n');f.flush();print(r['name'],x['ending'],x['match'],x['paid'],x['bytes'],flush=True)
