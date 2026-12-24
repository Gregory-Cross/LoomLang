"""One offer at a time, paid-sum check, stream hash, no raw records retained."""
import json,hashlib,subprocess,tempfile,time,os,resource,fcntl,sys
from pathlib import Path
from grid import matrices,ARMS,doc,enc
ROOT=Path(__file__).resolve().parent
LOCK=ROOT.parents[1]/'loom-workshop-r5/build.lock'
CAP=512*1024*1024; LINE=1024*1024
def preexec():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(arm,d,expected,observer='ordinary'):
 b=enc(d);exe=ROOT/('eval3' if arm=='tuple-e3' else 'eval4')/'evaluator'
 digest=hashlib.sha256();size=lines=commits=0;paid=[0,0];reason=None;last=None
 lockstart=time.monotonic()
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err,LOCK.open('r') as lock:
  inp.write(b);inp.seek(0)
  while True:
   try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);break
   except BlockingIOError:
    if time.monotonic()-lockstart>180:raise TimeoutError('shared lock wait')
    time.sleep(.1)
  t=time.monotonic()
  p=subprocess.Popen(['timeout','--signal=TERM','--kill-after=2s','60',str(exe),d['batch']+'/'+d['start'],observer,'program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=preexec)
  while True:
   line=p.stdout.readline(LINE+1)
   if not line:break
   size+=len(line);digest.update(line)
   if len(line)>LINE:reason='line-cap';p.stdout.close();break
   if size>CAP:reason='stream-cap';p.stdout.close();break
   lines+=1
   try:r=json.loads(line)
   except ValueError:reason='invalid-json';continue
   if r.get('kind')=='private-event':
    debit=r.get('event_debit',[0,0]);paid=[x+y for x,y in zip(paid,debit)]
    commits+=int('commit' in r.get('terminal',{}))
    if r.get('committed_pair')!=paid or r.get('committed_prefix_after')!=commits:reason='accounting-mismatch'
   last=r
  p.stdout.close();_,status,ru=os.wait4(p.pid,0);rc=os.waitstatus_to_exitcode(status);p.returncode=rc
  elapsed=time.monotonic()-t;fcntl.flock(lock,fcntl.LOCK_UN)
  err.seek(0);e=err.read(1_000_001)
 if rc:reason=reason or ('timeout' if rc==124 else 'nonzero-exit')
 ending=last.get('projection') if last and last.get('kind')=='public-projection' else None
 if not ending:reason=reason or 'no-projection'
 value=ending.get('result') if ending else None
 return dict(arm=arm,observer=observer,start_sha256=hashlib.sha256(b).hexdigest(),start_bytes=len(b),record_sha256=digest.hexdigest(),record_bytes=size,lines=lines,commits=commits,paid=paid,complete=reason is None,reason=reason,exit=rc,stderr_bytes=len(e),stderr_sha256=hashlib.sha256(e).hexdigest(),elapsed=round(elapsed,4),peak_rss_kib=ru.ru_maxrss,result=value,expected=expected,matches_expected=reason is None and value==expected)
def expected(mode):return 'linear.0(⟨⟩)' if mode=='SAT' else 'linear.1(⟨⟩)'
def execute():
 done={};out=ROOT/'GRID-RESULTS.jsonl'
 if out.exists():
  for line in out.read_text().splitlines():
   z=json.loads(line);done[(z['n'],z['mode'],z['arm'],z['observer'])]=z
 stop={(z['mode'],z['arm']) for z in done.values() if z.get('observer')=='ordinary' and z.get('attempted') and not z.get('complete')}
 with out.open('a') as f:
  for n,m,mode,rows,w in matrices():
   # check own math expected, independently of program
   if mode=='SAT': assert all(((row&w).bit_count()&1)==(row>>n) for row in rows)
   else:
    x=0
    for i,row in enumerate(rows):
     if (w>>i)&1:x^=row
    assert x==1<<n
   for arm in ARMS:
    k=(n,mode,arm,'ordinary')
    if k in done:continue
    if (mode,arm) in stop:z=dict(arm=arm,observer='ordinary',attempted=False,complete=False,reason='larger-after-first-incomplete')
    else:
     z=run(arm,doc(arm,n,m,mode,rows,w),expected(mode));z['attempted']=True
     if not z['complete']:stop.add((mode,arm))
    z.update(n=n,m=m,mode=mode);f.write(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
    print({k:z.get(k) for k in ('n','mode','arm','complete','matches_expected','reason','elapsed')},flush=True)
    if z.get('complete') and not z.get('matches_expected'):
     raise SystemExit('STOP complete wrong answer; preserve first result')
  # linked-exact supplemental on n4 only, priced selection fixed before run.
  for n,m,mode,rows,w in matrices():
   if n!=4:break
   for arm in ARMS:
    if (n,mode,arm,'linked-exact') in done:continue
    d=doc(arm,n,m,mode,rows,w,name=f'{arm}-{mode}-{n}-linked');d['selection']=['main','s1',1]
    z=run(arm,d,expected(mode),'linked-exact');z.update(n=n,m=m,mode=mode,attempted=True);f.write(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
if __name__=='__main__':execute()
