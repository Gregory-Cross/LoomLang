"""Exact E4 reference stream comparison, no raw events saved."""
import json,sys,time,os,tempfile,subprocess,resource,fcntl,hashlib,copy,signal
from pathlib import Path
from start import make_start,raw,P
from networks import fails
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
   try:r=json.loads(l,parse_int=lambda d:int(d) if len(d)<=100 else d)
   except ValueError as exc:reason=reason or ('JSON parse error: '+str(exc)[:200]);continue
   if r.get('kind')=='private-event':
    paid=[x+y for x,y in zip(paid,r.get('event_debit',[0,0]))];commits+=int('commit' in r.get('terminal',{}))
    if paid!=r.get('committed_pair') or commits!=r.get('committed_prefix_after'):reason=reason or 'accounting mismatch'
   last=r
  p.stdout.close();_,st,ru=os.wait4(p.pid,0);rc=os.waitstatus_to_exitcode(st);p.returncode=rc
  elapsed=time.monotonic()-t;fcntl.flock(lk,fcntl.LOCK_UN);err.seek(0);errs=err.read()
 end=last.get('projection') if last and last.get('kind')=='public-projection' else None
 if rc==124 or rc==137:reason='time cap 60s'
 if rc and not reason:reason='nonzero exit'
 if not end:reason=reason or 'no projection'
 result=end.get('result') if end else None
 return dict(id=id,input=v,grant=grant,paid=paid,bytes=nb,sha256=di.hexdigest(),commits=commits,lines=lines,maxline=maxline,start_sha256=hashlib.sha256(b).hexdigest(),start_bytes=len(b),seconds=round(elapsed,6),including_lock=round(time.monotonic()-t0,6),peak_rss_kib=ru.ru_maxrss,result=result,stop=end.get("stop") if end else None,exit=rc,reason=reason,complete=not reason,expected=expect,stderr_sha256=hashlib.sha256(errs).hexdigest(),stderr_bytes=len(errs),diagnostic=errs.decode(errors='replace')[:250])

if __name__=='__main__':
 ev=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve();ids=sys.argv[3:]
 for d in map(json.loads,(HERE/'NETWORKS.jsonl').read_text().splitlines()):
  if not ids or d['id'] in ids:
   try:r=run([d['n'],d['c']],d['id'],d['first'],ev,lock)
   except TimeoutError:print(json.dumps(dict(id=d['id'],reason='lock timeout no child')),flush=True);continue
   print(json.dumps(r),flush=True)
