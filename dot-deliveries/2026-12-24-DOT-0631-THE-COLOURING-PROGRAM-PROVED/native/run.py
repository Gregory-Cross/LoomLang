"""Stream exact public reference offers; retain only hashes, aggregate/public outcome."""
from pathlib import Path
import argparse,hashlib,json,time,os,resource,subprocess,selectors,tempfile,signal,fcntl
ap=argparse.ArgumentParser();ap.add_argument('work',type=Path);ap.add_argument('lock',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--groups',nargs='+',default=['prior44','known','planted','grant']);args=ap.parse_args()
H=lambda b:hashlib.sha256(b).hexdigest()
def limits():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def expire(*_):raise TimeoutError('slot wait')
signal.signal(signal.SIGALRM,expire)
def run(b,observer):
 d=json.loads(b);h=hashlib.sha256();size=lines=events=commits=0;paid=[0,0];last=None;why=None;stderr=bytearray();buf=bytearray();t=time.monotonic();deadline=t+60
 with tempfile.TemporaryFile() as inp:
  inp.write(b);inp.seek(0)
  p=subprocess.Popen([str(args.work/'ref-build/evaluator'),d['batch']+'/'+d['start'],observer,'program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=limits,start_new_session=True)
  sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,0);sel.register(p.stderr,selectors.EVENT_READ,1)
  cap=512<<20
  while sel.get_map():
   remain=deadline-time.monotonic()
   if remain<=0:why='timeout';break
   for k,_ in sel.select(remain):
    x=k.data;z=os.read(k.fileobj.fileno(),min(65536,cap+1-size if not x else (1<<20)+1-len(stderr)))
    if not z:sel.unregister(k.fileobj);continue
    if x:
     stderr.extend(z)
     if len(stderr)>1<<20:why='stderr cap';break
    else:
     size+=len(z);h.update(z);buf.extend(z)
     while (i:=buf.find(b'\n'))>=0:
      l=bytes(buf[:i]);del buf[:i+1];lines+=1
      try:r=json.loads(l)
      except ValueError:why='record JSON';break
      if r.get('kind')=='private-event':
       events+=1;paid=[a+b for a,b in zip(paid,r['event_debit'])];commits+=int('commit'in r.get('terminal',{}))
       if paid!=r.get('committed_pair') or commits!=r.get('committed_prefix_after'):why='aggregate mismatch';break
      last=r
     if why:break
     if size>cap:why='stream cap';break
     if len(buf)>8<<20:why='line cap';break
   if why:break
  sel.close();p.stdout.close();p.stderr.close()
  if why:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
  try:p.wait(timeout=max(0.01,deadline-time.monotonic()))
  except subprocess.TimeoutExpired:
   why=why or 'timeout'
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   p.wait()
 pr=last.get('projection',{}) if last else {};result=pr.get('result');stop=pr.get('stop');axis=stop.get('axis') if isinstance(stop,dict) else None
 terminal=(last or {}).get('kind')
 complete=not why and p.returncode==0 and not buf and terminal=='public-projection'
 cls='incomplete' if why else 'result' if complete and result is not None else 'stop' if complete and stop is not None else 'logical-failure' if complete else 'pre-entry' if terminal=='pre-entry' else 'document-refusal' if p.returncode==2 else 'incomplete'
 return dict(exit=p.returncode,kind=cls,result=result,axis=axis,paid=paid,events=events,commits=commits,bytes=size,lines=lines,sha256=h.hexdigest(),complete=complete,reason=why,seconds=round(time.monotonic()-t,6),stderr_sha=H(stderr),stderr_bytes=len(stderr))
with args.out.open('w') as f:
 for row in json.loads((args.work/'PLAN.json').read_text()):
  if row['group'] not in args.groups:continue
  b=(args.work/'starts'/(row['name']+'.json')).read_bytes();assert H(b)==row['start_sha']
  for observer in row['observers']:
   with args.lock.open('rb') as lock:
    try:signal.alarm(180);fcntl.flock(lock,fcntl.LOCK_EX)
    except TimeoutError:print('deferred',row['name'],observer,flush=True);continue
    finally:signal.alarm(0)
    try:r=run(b,observer)
    finally:fcntl.flock(lock,fcntl.LOCK_UN)
   st=row['expected_stop'];r['match']=bool(r['complete'] and ((r['kind']=='stop' and st==r['axis'] and all(a<=b for a,b in zip(r['paid'],row['grant']))) if st else (r['kind']=='result' and str(r['result'])==str(row['expected']) and r['paid']==row['price'])))
   r.update({k:row[k] for k in ['name','group','start_sha','expected','price','grant','expected_stop','prior']},observer=observer)
   f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
   print(row['name'],observer,r['kind'],r['match'],r['paid'],r['bytes'],r['seconds'],flush=True)
