"""One exact E4 ordinary child; stream and hash, no raw written."""
import json,subprocess,tempfile,time,resource,fcntl,os,hashlib,signal
from pathlib import Path
ROOT=Path(__file__).resolve().parent
LOCK=ROOT.parents[1]/'loom-workshop-r5/build.lock'
CAP=512*1024*1024;LINE=1024*1024
def preexec():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(doc,expected=None):
 b=json.dumps(doc,separators=(',',':')).encode();exe=os.environ['EVALUATOR601'];h=hashlib.sha256();n=lines=commits=0;paid=[0,0];reason=None;last=None
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err,LOCK.open('r') as lock:
  inp.write(b);inp.seek(0);t=time.monotonic()
  def alarm(signum,frame):raise TimeoutError('shared lock wait')
  prev=signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
  try:fcntl.flock(lock,fcntl.LOCK_EX)
  finally:signal.alarm(0);signal.signal(signal.SIGALRM,prev)
  t=time.monotonic()
  p=subprocess.Popen(['timeout','--signal=TERM','--kill-after=2s','60',exe,doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=preexec)
  while True:
   line=p.stdout.readline(LINE+1)
   if not line:break
   n+=len(line);h.update(line)
   if len(line)>LINE:reason='line-cap';p.stdout.close();break
   if n>CAP:reason='stream-cap';p.stdout.close();break
   lines+=1
   try:r=json.loads(line)
   except ValueError:reason='invalid-json';continue
   if r.get('kind')=='private-event':
    debit=r.get('event_debit',[0,0]);paid=[x+y for x,y in zip(paid,debit)]
    commits+=int('commit' in r.get('terminal',{}))
    if r.get('committed_pair')!=paid or r.get('committed_prefix_after')!=commits:reason='accounting-mismatch'
   last=r
  p.stdout.close();_,status,ru=os.wait4(p.pid,0);rc=os.waitstatus_to_exitcode(status);p.returncode=rc
  elapsed=time.monotonic()-t;fcntl.flock(lock,fcntl.LOCK_UN);err.seek(0);e=err.read(1_000_001)
 if rc:reason=reason or ('timeout' if rc==124 else 'nonzero-exit')
 end=last.get('projection') if last and last.get('kind')=='public-projection' else None
 if not end:reason=reason or 'no-projection'
 val=end.get('result') if end else None
 # Public projection's result may be textual natural; normalize expected via str.
 if expected is None:ok=reason is None
 elif expected=='reject':ok=reason is None and val not in ('1',1)
 else:ok=reason is None and str(val)==str(expected)
 return dict(start_sha256=hashlib.sha256(b).hexdigest(),start_bytes=len(b),record_sha256=h.hexdigest(),record_bytes=n,lines=lines,commits=commits,paid=paid,complete=reason is None,reason=reason,exit=rc,stderr_bytes=len(e),stderr_sha256=hashlib.sha256(e).hexdigest(),elapsed=round(elapsed,4),peak_rss_kib=ru.ru_maxrss,result=val,expected=expected,match=ok)
