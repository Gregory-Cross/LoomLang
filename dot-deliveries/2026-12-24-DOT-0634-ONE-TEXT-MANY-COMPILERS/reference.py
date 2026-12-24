"""Bounded one-process-at-a-time reference capture; no raw records retained."""
import hashlib,json,os,sys,subprocess,resource,selectors,tempfile,signal,time,fcntl
from pathlib import Path
sys.set_int_max_str_digits(0)
w=Path(sys.argv[1]);lock=Path(sys.argv[2]);dest=Path(sys.argv[3])
H=lambda b:hashlib.sha256(b).hexdigest()
def lim():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def expire(*_):raise TimeoutError
signal.signal(signal.SIGALRM,expire)
def cap(b):
 doc=json.loads(b);key=doc.get('fixture_key') or doc['batch']+'/'+doc['start'];key+=('/'+doc['reading']) if 'reading'in doc else ''
 h=hashlib.sha256();eh=hashlib.sha256();size=lines=es=events=0;paid=[0,0];buf=bytearray();err=bytearray();last=None;why=None;t=time.monotonic();deadline=t+60
 with tempfile.TemporaryFile() as inp:
  inp.write(b);inp.seek(0);p=subprocess.Popen([str(w/'ref-build/evaluator'),key,'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=lim,start_new_session=True)
  sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,0);sel.register(p.stderr,selectors.EVENT_READ,1)
  while sel.get_map():
   rem=deadline-time.monotonic()
   if rem<=0:why='timeout';break
   for k,_ in sel.select(rem):
    z=os.read(k.fileobj.fileno(),min(65536,((1<<20)+1-es) if k.data else ((512<<20)+1-size)))
    if not z:sel.unregister(k.fileobj);continue
    if k.data:
     es+=len(z);eh.update(z);err.extend(z)
     if es>1<<20:why='stderr-cap';break
    else:
     size+=len(z);h.update(z);buf.extend(z)
     while (i:=buf.find(b'\n'))>=0:
      l=bytes(buf[:i]);del buf[:i+1];lines+=1
      try:r=json.loads(l)
      except ValueError:why='record syntax';break
      if r.get('kind')=='private-event':
       events+=1;paid=[x+y for x,y in zip(paid,r['event_debit'])]
       if paid!=r.get('committed_pair'):why='paid mismatch';break
      last=r
     if why:break
     if size>512<<20:why='stream-cap';break
     if len(buf)>8<<20:why='line-cap';break
   if why:break
  sel.close();p.stdout.close();p.stderr.close()
  if why:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,deadline-time.monotonic()))
  except subprocess.TimeoutExpired:
   why=why or 'timeout'
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   p.wait()
 cls='incomplete';val=None;axis=None
 if not why and not buf:
  if p.returncode==2 and size==0 and err.startswith((b'program:',b'reader:',b'document:',b'refused:')):cls='document-refusal'
  elif p.returncode==0 and last:
   if last.get('kind')=='pre-entry':cls='report'
   elif last.get('kind')=='public-projection':
    r=last['projection']
    if 'result'in r:cls='result';val=r['result']
    elif 'stop'in r:cls='stop';axis=r['stop'].get('axis')
    elif 'failure'in r:cls='failure'
 return dict(ending=cls,result=val,axis=axis,exit=p.returncode,reason=why,paid=paid,events=events,bytes=size,lines=lines,sha256=h.hexdigest(),stderr_bytes=es,stderr_sha=eh.hexdigest(),seconds=round(time.monotonic()-t,6))
with dest.open('w') as f:
 for row in json.loads((w/'PLAN.json').read_text()):
  b=(w/'starts'/(row['name']+'.json')).read_bytes();assert H(b)==row['start_sha']
  with lock.open('rb') as l:
   try:signal.alarm(180);fcntl.flock(l,fcntl.LOCK_EX)
   except TimeoutError:print('deferred',row['name']);continue
   finally:signal.alarm(0)
   try:r=cap(b)
   finally:fcntl.flock(l,fcntl.LOCK_UN)
  e=row['expected'];val=r['result']
  if row['group']=='long':
   assert isinstance(e,dict);r['forecast_match']=r['ending']=='result' and H(str(val).encode())==e['result_decimal_sha256']
   if val is not None:r['result']={'decimal_sha256':H(str(val).encode()),'digits':len(str(val))}
  elif isinstance(e,dict):
   if 'result'in e:r['forecast_match']=r['ending']=='result' and str(e['result'])==str(val)
   elif 'stop'in e:r['forecast_match']=r['ending']=='stop' and e['stop'].get('axis')==r['axis']
   elif 'failure'in e:r['forecast_match']=r['ending']=='failure'
   else:r['forecast_match']=False
  else:r['forecast_match']=r['ending']==e
  if r['result'] is not None and len(str(r['result']))>200:r['result']={'display_sha256':H(str(r['result']).encode()),'display_length':len(str(r['result']))}
  r.update({k:v for k,v in row.items() if k!='bytes'},start_bytes=row['bytes']);f.write(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n');f.flush()
  print(row['name'],r['ending'],r['forecast_match'],r['bytes'],r['seconds'],flush=True)
