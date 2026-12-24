"""Selected accounting and ordinary projection; all raw stream bytes hashed/discarded."""
import json,sys,time,tempfile,subprocess,resource,fcntl,hashlib,signal,os
from pathlib import Path
from start import raw,make
HERE=Path(__file__).resolve().parent
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(arm,c,id,expect,ev,lock,override=None,program=None):
 try:d=make(arm,c,id,override=override,program=program)
 except ValueError as e:return dict(arm=arm,id=id,expected=expect,reason='converter refused',diagnostic=str(e),complete=False)
 b=raw(d);t0=time.monotonic();di=hashlib.sha256();nb=lines=commits=maxline=0;paid=[0,0];last=None;reason=None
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
   except ValueError:reason=reason or 'JSON parse error';continue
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
 return dict(arm=arm,id=id,expected=expect,paid=paid,bytes=nb,lines=lines,commits=commits,maxline=maxline,sha256=di.hexdigest(),start_sha256=hashlib.sha256(b).hexdigest(),start_bytes=len(b),seconds=round(elapsed,6),including_lock=round(time.monotonic()-t0,6),peak_rss_kib=ru.ru_maxrss,result=result,stop=stop,exit=rc,reason=reason,complete=not reason,match=not reason and str(result)==str(expect),stderr_sha256=hashlib.sha256(errs).hexdigest(),stderr_bytes=len(errs),diagnostic=errs.decode(errors='replace')[:250])
if __name__=='__main__':
 ev=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve();arms=sys.argv[3].split(',');ids=set(sys.argv[4:]);stops=set()
 # prior actual caps only, not converter refusal
 for f in sorted(HERE.glob('RUN-*.jsonl')):
  for r in map(json.loads,f.read_text().splitlines()):
   if r.get('reason') in ('time cap 60s','stream/line cap'):
    stops.add((r['arm'],r['family']))
 for c in map(json.loads,(HERE/'PANEL.jsonl').read_text().splitlines()):
  if ids and c['id'] not in ids:continue
  for a in arms:
   family=c['family']
   if (a,family) in stops:
    r=dict(arm=a,id=c['id'],reason='NOT RUN after cap',complete=False,expected=c['expected'])
   else:
    try:r=run(a,c,c['id'],c['expected'],ev,lock)
    except TimeoutError:r=dict(arm=a,id=c['id'],reason='lock timeout no child',complete=False,expected=c['expected'])
    if r['reason'] in ('time cap 60s','stream/line cap'):stops.add((a,family))
   r['family']=family;print(json.dumps(r),flush=True)
