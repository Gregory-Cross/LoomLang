"""One bounded exact evaluator start at a time; aggregate public outcome only."""
from pathlib import Path
import argparse,json,sys,hashlib,subprocess,resource,selectors,os,signal,fcntl,time,tempfile
sys.set_int_max_str_digits(0)
ap=argparse.ArgumentParser();ap.add_argument('work',type=Path);ap.add_argument('ref',type=Path);ap.add_argument('lock',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--group',required=True);a=ap.parse_args()
H=lambda b:hashlib.sha256(b).hexdigest()
def lim():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def expire(*_):raise TimeoutError
signal.signal(signal.SIGALRM,expire)
def run(b,o):
 d=json.loads(b);key=d['batch']+'/'+d['start'];h=hashlib.sha256();eh=hashlib.sha256();size=lines=es=events=0;paid=[0,0];buf=bytearray();last=None;why=None;t=time.monotonic();deadline=t+60
 with tempfile.TemporaryFile() as inp:
  inp.write(b);inp.seek(0);p=subprocess.Popen([str(a.ref),key,o,'program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=lim,start_new_session=True)
  sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,0);sel.register(p.stderr,selectors.EVENT_READ,1)
  while sel.get_map():
   rem=deadline-time.monotonic()
   if rem<=0:why='timeout';break
   for k,_ in sel.select(rem):
    z=os.read(k.fileobj.fileno(),min(65536,((1<<20)+1-es) if k.data else ((512<<20)+1-size)))
    if not z:sel.unregister(k.fileobj);continue
    if k.data:
     eh.update(z);es+=len(z)
     if es>1<<20:why='stderr cap';break
    else:
     buf.extend(z);h.update(z);size+=len(z)
     while (i:=buf.find(b'\n'))>=0:
      line=bytes(buf[:i]);del buf[:i+1];lines+=1
      try:r=json.loads(line)
      except ValueError:why='record syntax';break
      if r.get('kind')=='private-event':
       events+=1;paid=[x+y for x,y in zip(paid,r['event_debit'])]
       if paid!=r.get('committed_pair'):why='aggregate mismatch';break
      last=r
     if why:break
     if size>512<<20:why='stream cap';break
     if len(buf)>8<<20:why='line cap';break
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
 cls='incomplete';v=None
 if not why and not buf and p.returncode==0 and last:
  if last.get('kind')=='pre-entry':cls='report'
  elif last.get('kind')=='public-projection':
   pr=last['projection'];v=pr.get('result')
   cls='result' if v is not None else 'stop' if 'stop'in pr else 'failure'
 return dict(ending=cls,result=v,exit=p.returncode,reason=why,paid=paid,events=events,bytes=size,lines=lines,sha256=h.hexdigest(),stderr_bytes=es,stderr_sha=eh.hexdigest(),seconds=round(time.monotonic()-t,6))
with a.out.open('w') as f:
 for row in json.loads((a.work/'PLAN.json').read_text()):
  if row['group']!=a.group:continue
  b=(a.work/'starts'/(row['name']+'.json')).read_bytes();assert H(b)==row['start_sha']
  for o in row['observers']:
   with a.lock.open('rb') as l:
    try:signal.alarm(180);fcntl.flock(l,fcntl.LOCK_EX)
    except TimeoutError:print('deferred',row['name'],o);continue
    finally:signal.alarm(0)
    try:r=run(b,o)
    finally:fcntl.flock(l,fcntl.LOCK_UN)
   r['match']=r['ending']=='result' and str(r['result'])==row['expected'];r.update(row,observer=o)
   f.write(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n');f.flush()
   print(row['name'],o,r['ending'],r['match'],r['paid'],flush=True)
   if not r['match']:print('Recorded nonmatching or incomplete result; continuing frozen panel.',flush=True)
