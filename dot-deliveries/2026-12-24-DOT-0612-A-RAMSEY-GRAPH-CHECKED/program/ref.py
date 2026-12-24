"""One bounded exact reference child; public result and totals only."""
import json,sys,time,tempfile,subprocess,resource,fcntl,hashlib,signal,os
from pathlib import Path
from start import start,raw
ROOT=Path(__file__).resolve().parent;Q=ROOT.parent;W=Path((ROOT/'private-build-path').read_text().strip())
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def expected(result,e):
 if e.get('reject'):return result in ('truth.0(⟨⟩)','option.0(⟨⟩)')
 return result==('ramsey.0(⟨⟩)' if e['tag']==0 else f'ramsey.{e["tag"]}({e["mask"]})')
def run(d,e):
 b=raw(d);h=hashlib.sha256();nb=lines=commits=0;paid=[0,0];last=None;reason=None
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err,(Q.parent/'loom-workshop-r5/build.lock').open('r') as lk:
  inp.write(b);inp.seek(0)
  def expire(*_):raise TimeoutError('shared lock')
  old=signal.signal(signal.SIGALRM,expire);signal.alarm(180)
  try:fcntl.flock(lk,fcntl.LOCK_EX)
  finally:signal.alarm(0);signal.signal(signal.SIGALRM,old)
  t=time.monotonic()
  p=subprocess.Popen(['timeout','--signal=TERM','--kill-after=2s','60',str(W/'eval4/evaluator'),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=cap)
  while True:
   l=p.stdout.readline((8<<20)+1)
   if not l:break
   nb+=len(l);h.update(l);lines+=1
   if nb>512*1024*1024 or len(l)>8<<20:reason='stream/line cap';p.stdout.close();break
   try:r=json.loads(l)
   except ValueError:reason=reason or 'JSON error';continue
   if r.get('kind')=='private-event':
    paid=[a+b for a,b in zip(paid,r.get('event_debit',[0,0]))];commits+=int('commit' in r.get('terminal',{}))
    if paid!=r.get('committed_pair') or commits!=r.get('committed_prefix_after'):reason=reason or 'accounting mismatch'
   last=r
  p.stdout.close();_,st,ru=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(st)
  elapsed=time.monotonic()-t;fcntl.flock(lk,fcntl.LOCK_UN);err.seek(0);errs=err.read(1<<20)
 end=last.get('projection') if last and last.get('kind')=='public-projection' else None
 if p.returncode:reason=reason or ('time cap' if p.returncode==124 else 'nonzero exit')
 if not end:reason=reason or 'no projection'
 if end and end.get('stop'):reason=reason or 'logical stop'
 result=end.get('result') if end else None
 return dict(expected=e,paid=paid,bytes=nb,lines=lines,commits=commits,sha256=h.hexdigest(),start_sha256=hashlib.sha256(b).hexdigest(),start_bytes=len(b),seconds=round(elapsed,6),peak_rss_kib=ru.ru_maxrss,result=result,exit=p.returncode,reason=reason,complete=not reason,match=not reason and expected(result,e),stderr_sha=hashlib.sha256(errs).hexdigest(),stderr_bytes=len(errs),diagnostic=errs.decode(errors='replace')[:200])
if __name__=='__main__':
 done=set();out=ROOT/'REF.jsonl'
 if out.exists():done={x['name'] for x in map(json.loads,out.read_text().splitlines())}
 ids=set(sys.argv[1:]);rows=json.loads((ROOT/'PANEL.json').read_text())
 with out.open('a') as f:
  for c in rows:
   name=c['name']
   if name in done or (ids and name not in ids):continue
   d=start(c['input'],name);assert hashlib.sha256(raw(d)).hexdigest()==c['start_sha256']
   try:z=run(d,c['expect'])
   except TimeoutError:sys.exit(75)
   z['name']=name;f.write(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
   print(name,z['complete'],z['match'],z['result'],z['reason'],z['seconds'],z['paid'],flush=True)
   if z['complete'] and not z['match']:sys.exit('STOP wrong complete result')
