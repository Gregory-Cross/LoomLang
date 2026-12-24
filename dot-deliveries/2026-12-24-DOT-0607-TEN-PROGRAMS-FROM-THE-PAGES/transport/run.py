"""Transport only. No edits to submitted source, no algorithm, no expected outputs."""
import json,sys,time,tempfile,subprocess,resource,fcntl,hashlib,signal,os
from pathlib import Path
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def main(path,ev,lock):
 b=path.read_bytes();t0=time.monotonic();di=hashlib.sha256();nb=lines=commits=maxline=0;paid=[0,0];last=None;reason=None
 try:
  d=json.loads(b);key=d['batch']+'/'+d['start']
 except (ValueError,KeyError,TypeError):key='mine/first'
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err,open(lock,'r') as lk:
  inp.write(b);inp.seek(0)
  def wait_timeout(*_):raise TimeoutError('shared lock')
  old=signal.signal(signal.SIGALRM,wait_timeout);signal.alarm(180)
  try:fcntl.flock(lk,fcntl.LOCK_EX)
  except TimeoutError:
   print(json.dumps(dict(start_sha256=hashlib.sha256(b).hexdigest(),reason='lock timeout no child',complete=False)));return
  finally:signal.alarm(0);signal.signal(signal.SIGALRM,old)
  t=time.monotonic()
  p=subprocess.Popen(['timeout','--signal=TERM','--kill-after=2s','60',str(ev),key,'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=cap)
  while True:
   l=p.stdout.readline((8<<20)+1)
   if not l:break
   nb+=len(l);di.update(l);lines+=1;maxline=max(maxline,len(l))
   if nb>2<<30 or len(l)>8<<20:reason='stream/line cap';p.stdout.close();break
   try:r=json.loads(l,parse_int=lambda s:int(s) if len(s)<=100 else s)
   except ValueError:reason=reason or 'JSON parse error';continue
   if r.get('kind')=='private-event':
    debit=r.get('event_debit');pair=r.get('committed_pair');prefix=r.get('committed_prefix_after')
    if not isinstance(debit,list) or len(debit)!=2:reason=reason or 'missing debit'
    else:paid=[x+y for x,y in zip(paid,debit)]
    commits+=int('commit' in r.get('terminal',{}))
    if paid!=pair or commits!=prefix:reason=reason or 'accounting mismatch'
   last=r
  p.stdout.close();_,st,ru=os.wait4(p.pid,0);rc=os.waitstatus_to_exitcode(st);p.returncode=rc
  elapsed=time.monotonic()-t;fcntl.flock(lk,fcntl.LOCK_UN);err.seek(0);errs=err.read()
 end=last.get('projection') if last and last.get('kind')=='public-projection' else None
 if rc in (124,137):reason='time cap 60s'
 if rc and not reason:reason='nonzero exit'
 if not end:reason=reason or 'no projection'
 result=end.get('result') if end else None
 stop=end.get('stop') if end else None
 if stop is not None:reason=reason or 'projection stop'
 # A refused/pre-entry error may be a whole report with no projection. Show safe reason/diagnostic from its top-level object only.
 report_kind=last.get('kind') if last else None
 print(json.dumps(dict(start_sha256=hashlib.sha256(b).hexdigest(),start_bytes=len(b),paid=paid,bytes=nb,lines=lines,commits=commits,maxline=maxline,sha256=di.hexdigest(),seconds=round(elapsed,6),including_lock=round(time.monotonic()-t0,6),peak_rss_kib=ru.ru_maxrss,result=result,stop=stop,report_kind=report_kind,exit=rc,reason=reason,complete=not reason,stderr_sha256=hashlib.sha256(errs).hexdigest(),stderr_bytes=len(errs),diagnostic=errs.decode(errors='replace')[:2000]),ensure_ascii=False))
if __name__=='__main__':
 if len(sys.argv)!=4:raise SystemExit('usage: run.py START.json EVALUATOR LOCK')
 main(*(Path(x).resolve() for x in sys.argv[1:]))
