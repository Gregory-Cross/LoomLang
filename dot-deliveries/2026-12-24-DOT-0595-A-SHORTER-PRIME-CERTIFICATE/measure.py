"""Exact E4 reference stream comparison, no raw events saved."""
import json,sys,time,os,tempfile,subprocess,resource,fcntl,hashlib,copy,signal
from pathlib import Path
from start import make_start,raw,P
HERE=Path(__file__).resolve().parent
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(v,id,expect,ev,lock,grant=(10**12,10**10),program=None):
 d=make_start(v,id,grant,program);b=raw(d);t0=time.monotonic();di=hashlib.sha256();nb=lines=commits=maxline=0;paid=[0,0];last=None;reason=None
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err,open(lock,'r') as lk:
  inp.write(b);inp.seek(0)
  def lock_timeout(*_):raise TimeoutError('shared lock')
  old_handler=signal.signal(signal.SIGALRM,lock_timeout);signal.alarm(180)
  try:fcntl.flock(lk,fcntl.LOCK_EX)
  finally:signal.alarm(0);signal.signal(signal.SIGALRM,old_handler)
  t=time.monotonic();p=subprocess.Popen(['timeout','--signal=TERM','--kill-after=2s','60',str(ev),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=cap)
  while True:
   l=p.stdout.readline((8<<20)+1)
   if not l:break
   nb+=len(l);di.update(l);lines+=1;maxline=max(maxline,len(l))
   if nb>2<<30 or len(l)>8<<20:reason='stream/line cap';p.stdout.close();break
   try:r=json.loads(l)
   except ValueError:reason=reason or 'partial line';continue
   if r.get('kind')=='private-event':
    paid=[x+y for x,y in zip(paid,r.get('event_debit',[0,0]))];commits+=int('commit' in r.get('terminal',{}))
    if paid!=r.get('committed_pair') or commits!=r.get('committed_prefix_after'):reason='accounting mismatch'
   last=r
  p.stdout.close();_,st,ru=os.wait4(p.pid,0);rc=os.waitstatus_to_exitcode(st);p.returncode=rc
  elapsed=time.monotonic()-t;fcntl.flock(lk,fcntl.LOCK_UN);err.seek(0);errs=err.read()
 end=last.get('projection') if last and last.get('kind')=='public-projection' else None
 if rc==124 or rc==137:reason='time cap 60s'
 if rc and not reason:reason='nonzero exit'
 if not end:reason=reason or 'no projection'
 result=end.get('result') if end else None
 return dict(id=id,input=v,grant=grant,paid=paid,bytes=nb,sha256=di.hexdigest(),commits=commits,lines=lines,maxline=maxline,start_sha256=hashlib.sha256(b).hexdigest(),start_bytes=len(b),seconds=round(elapsed,6),including_lock=round(time.monotonic()-t0,6),peak_rss_kib=ru.ru_maxrss,result=result,stop=end.get("stop") if end else None,exit=rc,reason=reason,complete=not reason,expect_yes=expect,match=not reason and ((str(result)=='1')==expect) and result is not None,stderr_sha256=hashlib.sha256(errs).hexdigest(),stderr_bytes=len(errs),diagnostic=errs.decode(errors='replace')[:250])
def cases():
 yield ('sample17',[17,1,4,3],True)
 yield ('sample97',[97,3,5,5],True)
 for n,v in [('wrong-a',[17,1,4,2]),('wrong-k',[17,2,4,3]),('zero-e',[17,1,0,3]),('wrong-n',[19,1,4,3])]:yield n,v,False
 for r in map(json.loads,(HERE/'PRIMES.jsonl').read_text().splitlines()):
  if 'n'in r:yield f'p{r["digits"]}',[r[k] for k in ('n','k','e','a')],True
def old_grant(id):
 return {'p50':(448807136,5889848),'p100':(2968269285,20254458),'p200':(23537377111,81757560)}.get(id,(10**12,10**10))
if __name__=='__main__':
 ev=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve();ids=sys.argv[3:]
 for id,v,e in cases():
  if not ids or id in ids:print(json.dumps(run(v,id,e,ev,lock,old_grant(id))),flush=True)
