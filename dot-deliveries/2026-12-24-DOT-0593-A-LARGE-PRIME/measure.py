"""Run exact regular evaluator, stream record; no stored raw events."""
from pathlib import Path
import sys,subprocess,tempfile,time,os,resource,fcntl,hashlib,json,copy
import old_bound as B
import start as S
from finder import certify,check
HERE=Path(__file__).resolve().parent
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(v,i,expected,ev,lock,hashonly=False):
 d=S.make_start(v,i);b=S.raw(d);start=time.monotonic();digest=hashlib.sha256();nb=lines=commits=mx=0;paid=[0,0];last=None;reason=None
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err,open(lock,'r') as lk:
  inp.write(b);inp.seek(0)
  while True:
   try:fcntl.flock(lk,fcntl.LOCK_EX|fcntl.LOCK_NB);break
   except BlockingIOError:
    if time.monotonic()-start>180:raise TimeoutError('lock wait')
    time.sleep(.1)
  t=time.monotonic()
  p=subprocess.Popen(['timeout','--signal=TERM','--kill-after=2s','90',str(ev),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=cap)
  while True:
   line=p.stdout.read(1<<20) if hashonly else p.stdout.readline((8<<20)+1)
   if not line:break
   nb+=len(line);digest.update(line);lines+=1
   if nb>(2<<30):
    reason='stream cap 2GiB';p.stdout.close();break
   if hashonly:continue
   mx=max(mx,len(line))
   if len(line)>8<<20:
    reason='line cap 8MiB';p.stdout.close();break
   try:r=json.loads(line)
   except ValueError:reason=reason or 'incomplete/invalid line';continue
   if r.get('kind')=='private-event':
    debit=r.get('event_debit',[0,0]);paid=[x+y for x,y in zip(paid,debit)]
    commits+=int('commit' in r.get('terminal',{}))
    if r.get('committed_pair')!=paid or r.get('committed_prefix_after')!=commits:reason='accounting mismatch'
   last=r
  p.stdout.close();_,status,ru=os.wait4(p.pid,0);rc=os.waitstatus_to_exitcode(status);p.returncode=rc
  elapsed=time.monotonic()-t;fcntl.flock(lk,fcntl.LOCK_UN);err.seek(0);errs=err.read()
 end=last.get('projection') if last and last.get('kind')=='public-projection' else None
 if rc==124 or rc==137:reason='time cap 90s'
 if rc and not reason:reason='nonzero exit'
 if not hashonly and not end:reason=reason or 'no projection'
 result=end.get('result') if end else None
 grant=B.bound(v)
 return {'id':i,'n':v[0],'size':B.size(v),'grant':grant,'paid':paid if not hashonly else None,'record_bytes':nb,'record_sha256':digest.hexdigest(),'max_line_bytes':mx if not hashonly else None,'lines':lines if not hashonly else None,'commits':commits if not hashonly else None,'start_sha256':hashlib.sha256(b).hexdigest(),'start_bytes':len(b),'elapsed_child':round(elapsed,6),'including_lock':round(time.monotonic()-start,6),'user_cpu':ru.ru_utime,'sys_cpu':ru.ru_stime,'peak_rss_kib':ru.ru_maxrss,'result':result,'exit':rc,'reason':reason,'complete':not reason and not hashonly,'matches_expected':not reason and not hashonly and (result=='prime.0(⟨⟩)')==expected and bool(result),'expected_yes':expected,'stderr_bytes':len(errs),'stderr_sha256':hashlib.sha256(errs).hexdigest(),'stderr_first':errs.decode(errors='replace')[:300],'hashonly':hashonly}
def cases():
 yield ('shelf7',S.value(7,certify(7)),True)
 for row in map(json.loads,(HERE/'PRIMES.jsonl').read_text().splitlines()):
  if 'proof' not in row:continue
  n,p,d=row['n'],row['proof'],row['digits'];assert check(n,p)
  yield (f'p{d}',S.value(n,p),True)
  f=copy.deepcopy(p);f['factors'][0]['t']+=1
  yield (f'wrong{d}',S.value(n,f),False)
  yield (f'composite{d}',S.value(n*3,p),False)
 yield ('composite49-valid-factor',(49,('case','claim',3,1,(7,7))),False)
if __name__=='__main__':
 ev=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve()
 wanted=sys.argv[3:]
 for i,v,e in cases():
  if not wanted or i in wanted:
   row=run(v,i,e,ev,lock,hashonly='hashonly' in wanted);print(json.dumps(row,ensure_ascii=False),flush=True)
