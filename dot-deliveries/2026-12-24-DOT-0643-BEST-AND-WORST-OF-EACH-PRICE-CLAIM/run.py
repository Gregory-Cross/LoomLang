"""Bounded exact regular evaluator, complete-pair comparisons only, no saved event text."""
import pathlib,json,sys,hashlib,subprocess,resource,signal,selectors,time,os,fcntl,tempfile,argparse
sys.set_int_max_str_digits(0)
ap=argparse.ArgumentParser();ap.add_argument('w',type=pathlib.Path);ap.add_argument('lock',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--groups',nargs='+',required=True);a=ap.parse_args();w=a.w
H=lambda b:hashlib.sha256(b).hexdigest()
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def expire(*_):raise TimeoutError
signal.signal(signal.SIGALRM,expire)
def run(b):
 d=json.loads(b);key=d['batch']+'/'+d['start'];h=hashlib.sha256();eh=hashlib.sha256();size=lines=es=events=0;buf=bytearray();paid=[0,0];why=None;last=None;t=time.monotonic();deadline=t+60
 with tempfile.TemporaryFile() as inp:
  inp.write(b);inp.seek(0);p=subprocess.Popen([str(w/'ref-build/evaluator'),key,'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap,start_new_session=True)
  sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,0);sel.register(p.stderr,selectors.EVENT_READ,1)
  while sel.get_map():
   rem=deadline-time.monotonic()
   if rem<=0:why='timeout';break
   for k,_ in sel.select(rem):
    z=os.read(k.fileobj.fileno(),min(65536,((1<<20)+1-es) if k.data else ((64<<20)+1-size)))
    if not z:sel.unregister(k.fileobj);continue
    if k.data:
     eh.update(z);es+=len(z)
     if es>1<<20:why='stderr cap';break
    else:
     buf.extend(z);h.update(z);size+=len(z)
     while (i:=buf.find(b'\n'))>=0:
      l=bytes(buf[:i]);del buf[:i+1];lines+=1
      try:r=json.loads(l)
      except ValueError:why='record syntax';break
      if r.get('kind')=='private-event':
       events+=1;paid=[x+y for x,y in zip(paid,r['event_debit'])]
       if paid!=r.get('committed_pair'):why='aggregate mismatch';break
      last=r
     if why:break
     if size>64<<20:why='stream cap';break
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
 cls='incomplete';value=None
 if not why and not buf and p.returncode==0 and last:
  if last.get('kind')=='pre-entry':cls='report'
  elif last.get('kind')=='public-projection':
   pr=last['projection'];value=pr.get('result')
   cls='result' if value is not None else 'stop' if 'stop'in pr else 'failure'
 return dict(ending=cls,result=value,exit=p.returncode,reason=why,paid=paid,events=events,bytes=size,lines=lines,sha256=h.hexdigest(),stderr_bytes=es,stderr_sha=eh.hexdigest(),seconds=round(time.monotonic()-t,6))
def match(r,e):
 if r['ending']!='result':return False
 v=r['result']
 if e=='sorting-yes':return v=='sorting.0(⟨⟩)'
 if e=='sorting-no':return isinstance(v,str)and v.startswith('sorting.1(')
 return str(v)==str(e)
rows=json.loads((w/'PLAN.json').read_text())
with a.out.open('w')as f:
 for row in rows:
  if row['group'] not in a.groups:continue
  b=(w/'starts'/(row['name']+'.json')).read_bytes();assert H(b)==row['start_sha']
  with a.lock.open('rb') as l:
   try:signal.alarm(180);fcntl.flock(l,fcntl.LOCK_EX)
   except TimeoutError:print('deferred',row['name'],flush=True);continue
   finally:signal.alarm(0)
   try:r=run(b)
   finally:fcntl.flock(l,fcntl.LOCK_UN)
  r['match']=match(r,row['expected']);r.update(row)
  f.write(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n');f.flush()
  if (not r['match']) or r['name'].endswith('-E4'):print(row['name'],r['ending'],r['match'],r['paid'],r['reason'],flush=True)
