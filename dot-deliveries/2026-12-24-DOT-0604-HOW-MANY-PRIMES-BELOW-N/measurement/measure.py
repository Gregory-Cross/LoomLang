"""Stream exact public projection and selected accounting; never retain raw events."""
import json,sys,time,tempfile,subprocess,resource,fcntl,hashlib,signal,os
from pathlib import Path
from start import P,T,raw,make_start
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(n,id,expect,ev,lock,grant=(10**15,10**15),program=P):
 d=make_start(n,id,grant,program);b=raw(d);t0=time.monotonic();di=hashlib.sha256();nb=lines=commits=maxline=0;paid=[0,0];last=None;reason=None
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err,open(lock,'r') as lk:
  inp.write(b);inp.seek(0)
  def wait_timeout(*_):raise TimeoutError('shared lock')
  old=signal.signal(signal.SIGALRM,wait_timeout);signal.alarm(180)
  try:fcntl.flock(lk,fcntl.LOCK_EX)
  finally:signal.alarm(0);signal.signal(signal.SIGALRM,old)
  t=time.monotonic()
  p=subprocess.Popen(['timeout','--signal=TERM','--kill-after=2s','60',str(ev),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=cap)
  while True:
   l=p.stdout.readline((8<<20)+1)
   if not l:break
   nb+=len(l);di.update(l);lines+=1;maxline=max(maxline,len(l))
   if nb>2<<30 or len(l)>8<<20:reason='stream/line cap';p.stdout.close();break
   try:r=json.loads(l,parse_int=lambda s:int(s) if len(s)<=100 else s)
   except ValueError as exc:reason=reason or 'JSON parse error';continue
   if r.get('kind')=='private-event':
    paid=[x+y for x,y in zip(paid,r.get('event_debit',[0,0]))];commits+=int('commit' in r.get('terminal',{}))
    if paid!=r.get('committed_pair') or commits!=r.get('committed_prefix_after'):reason=reason or 'accounting mismatch'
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
 return dict(id=id,N=n,grant=grant,paid=paid,bytes=nb,sha256=di.hexdigest(),commits=commits,lines=lines,maxline=maxline,start_sha256=hashlib.sha256(b).hexdigest(),start_bytes=len(b),seconds=round(elapsed,6),including_lock=round(time.monotonic()-t0,6),peak_rss_kib=ru.ru_maxrss,result=result,stop=stop,exit=rc,reason=reason,complete=not reason,expected=expect,match=not reason and str(result)==str(expect),stderr_sha256=hashlib.sha256(errs).hexdigest(),stderr_bytes=len(errs),diagnostic=errs.decode(errors='replace')[:250])
def pi(n):
 from math import isqrt
 if n<2:return 0
 x=bytearray(b'\1')*n;x[:2]=b'\0\0'
 for p in range(2,isqrt(n-1)+1):
  if x[p]:x[p*p:n:p]=b'\0'*((n-1-p*p)//p+1)
 return sum(x)
PANEL={'packed':[0,1,2,3,30,100,256,1000,1024,4096,10000,16384,65536,100000,1000000],'trial':[0,1,2,3,30,100,256,1000,1024,4096,10000]}
if __name__=='__main__':
 ev=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve();arm=sys.argv[3];ids=list(map(int,sys.argv[4:])) or PANEL[arm];stopped=False
 for n in ids:
  expected=pi(n)
  if stopped:r=dict(id=f'{arm}-{n}',N=n,expected=expected,reason='NOT RUN after frontier cap')
  else:
   try:r=run(n,f'{arm}-{n}',expected,ev,lock,program=P if arm=='packed' else T)
   except TimeoutError:r=dict(id=f'{arm}-{n}',N=n,expected=expected,reason='lock timeout no child')
   stopped=r['reason'] in ('time cap 60s','stream/line cap')
  print(json.dumps(r),flush=True)
