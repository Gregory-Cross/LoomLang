"""Bounded actual reference, stream/hash all bytes; only ending, paid totals and sizes retained."""
import argparse,hashlib,json,os,resource,selectors,signal,subprocess,tempfile,time,fcntl,re,itertools
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('work',type=Path);ap.add_argument('lock',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--group',choices=['scale-new','flip','malformed','scale-old'],required=True);ap.add_argument('--cap',type=int,default=512*1024**2);ap.add_argument('--seconds',type=int,default=60);args=ap.parse_args()
H=lambda b:hashlib.sha256(b).hexdigest()
w=args.work;cases={c['name']:c for c in json.loads((w/'CASES.json').read_text())};plan=json.loads((w/'PLAN.json').read_text())
def limit():resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def expire(*_):raise TimeoutError('shared slot180s')
signal.signal(signal.SIGALRM,expire)
def one(b,o):
 doc=json.loads(b);h=hashlib.sha256();nb=ln=0;paid=[0,0];commits=0;last=None;why='';err=bytearray();buf=bytearray();t=time.monotonic()
 with tempfile.TemporaryFile() as f:
  f.write(b);f.seek(0);p=subprocess.Popen([str(w/'ref-build/evaluator'),doc['batch']+'/'+doc['start'],o,'program-stdin',str(len(b))],stdin=f,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limit)
  sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,0);sel.register(p.stderr,selectors.EVENT_READ,1);deadline=t+args.seconds
  while sel.get_map():
   remain=deadline-time.monotonic()
   if remain<=0:why='timeout';break
   for k,_ in sel.select(remain):
    x=k.data;d=os.read(k.fileobj.fileno(),min(65536,(args.cap+1-nb) if x==0 else (1024**2+1-len(err))))
    if not d:sel.unregister(k.fileobj);continue
    if x==1:
     err.extend(d)
     if len(err)>1024**2:why='stderr cap';break
    else:
     h.update(d);nb+=len(d);buf.extend(d)
     while (i:=buf.find(b'\n'))>=0:
      l=bytes(buf[:i]);del buf[:i+1];ln+=1
      try:r=json.loads(l)
      except ValueError:why='record syntax';break
      if r.get('kind')=='private-event':
       paid=[x+y for x,y in zip(paid,r['event_debit'])];commits+=int('commit'in r.get('terminal',{}))
       if paid!=r.get('committed_pair') or commits!=r.get('committed_prefix_after'):why='accounting mismatch';break
      last=r
     if why:break
     if nb>args.cap:why='stream cap';break
     if len(buf)>8*1024**2:why='line cap';break
   if why:break
  sel.close();p.stdout.close();p.stderr.close()
  # Wait for exactly our child; kill only its own process group if bound met.
  if why:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
  # process should exit after both descriptors closed; bounded polling via wait4
  while True:
   pid,st,ru=os.wait4(p.pid,os.WNOHANG)
   if pid:break
   if time.monotonic()>=deadline:
    why=why or 'timeout'
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    pid,st,ru=os.wait4(p.pid,0);break
   time.sleep(.001)
  p.returncode=os.waitstatus_to_exitcode(st)
 result=None;cls='incomplete';complete=False;sample=None
 if not why and p.returncode==0 and not buf and last:
  if last.get('kind')=='public-projection':
   pr=last['projection'];result=pr.get('result')
   cls='result' if result is not None else ('stop' if 'stop'in pr else 'failure')
   complete=cls=='result';sample=H(json.dumps(pr,separators=(',',':'),ensure_ascii=False).encode())
   if not complete:why='logical '+cls
  elif last.get('kind')=='pre-entry':cls='report';why='pre-entry'
 elif not why:why='nonzero exit or absent projection'
 return {'exit':p.returncode,'class':cls,'result':result,'paid':paid,'commits':commits,'bytes':nb,'lines':ln,'sha256':h.hexdigest(),'seconds':round(time.monotonic()-t,6),'peak_rss_kib':ru.ru_maxrss,'reason':why,'complete':complete,'projection_sha':sample,'recognized_diagnostic':bool(re.search(rb'(?m)^(program:|reader:|document:|refused:)',err)),'stderr_bytes':len(err)}
def check(r,row):
 if not r['complete']:return None
 v=r['result']
 if row['scope']=='malformed':return v in ('truth.0(⟨⟩)','option.0(⟨⟩)')
 c=cases[row['case']]
 if c['expected_healthy']:return v=='ramsey.0(⟨⟩)'
 m=re.fullmatch(r'ramsey\.([12])\(([0-9]+)\)',v or '')
 if not m:return False
 mode=int(m[1]);mask=int(m[2]);F=c['F'];alive=c['live'];p=c['p']
 if row['which']=='old':
  vs=[i for i in range(p) if alive>>i&1]
  if mask>>len(vs):return False
  points=[v for i,v in enumerate(vs) if mask>>i&1]
 else:
  if mask>>p or mask&alive!=mask:return False
  points=[i for i in range(p) if mask>>i&1]
 r['witness_circle']=points
 return len(points)==c['k'] and all(bool(F[i]>>j&1)==(mode==1) for i,j in itertools.combinations(points,2))
def chosen(r):
 return (args.group=='scale-new' and r['scope']=='scale' and r['which']=='new') or (args.group=='scale-old' and r['scope']=='scale' and r['which']=='old') or args.group==r['scope']
with args.out.open('w') as g:
 for row in plan:
  if not chosen(row):continue
  b=(w/'starts'/(row['name']+'.json')).read_bytes();assert H(b)==row['start_sha']
  for o in row['observers']:
   with args.lock.open('rb') as lock:
    try:signal.alarm(180);fcntl.flock(lock,fcntl.LOCK_EX)
    except TimeoutError:print('deferred',row['name'],o,flush=True);continue
    finally:signal.alarm(0)
    try:r=one(b,o)
    finally:fcntl.flock(lock,fcntl.LOCK_UN)
   r.update(row,observer=o);r['matches_math']=check(r,row);r['visitor_200MB']=r['complete'] and r['bytes']<=200000000
   g.write(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n');g.flush()
   print(row['name'],o,r['class'],r['matches_math'],r['bytes'],r['seconds'],r['paid'],flush=True)
   if r['complete'] and not r['matches_math']:raise SystemExit('STOP incorrect completed mathematical result')
