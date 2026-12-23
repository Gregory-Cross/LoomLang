from pathlib import Path
import subprocess,resource,time,fcntl,json,sys,itertools
ROOT=Path(__file__).resolve().parents[2]
WORK=Path(__file__).resolve().parent
LOCK=ROOT/'loom-workshop-r5/build.lock'
BIN=WORK/'micro/bench'
MAX=8_000_000
MEM=1024**3
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM)); resource.setrlimit(resource.RLIMIT_FSIZE,(MAX+1,MAX+1))
def capture(args,data=None,timeout=5):
 start=time.monotonic()
 import tempfile
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  p=None; cap=None
  try:
   p=subprocess.run(args,input=data,stdout=o,stderr=e,timeout=timeout,preexec_fn=limit)
  except subprocess.TimeoutExpired: cap='timeout'
  o.seek(0); e.seek(0); out=o.read(MAX+1); err=e.read(MAX+1)
  if len(out)>MAX or len(err)>MAX: cap='stream'
  return dict(exit=p.returncode if p else None,capped=cap,wall_s=time.monotonic()-start),out,err
def batches(plan):
 import contextlib
 seq=iter(plan); first=next(seq,None)
 while first is not None:
  if (WORK/'STOP_AFTER_GROUP').exists(): raise SystemExit('stop requested at checkpoint')
  with LOCK.open('ab') as l:
   fcntl.flock(l,fcntl.LOCK_EX)
   deadline=time.monotonic()+4.6
   while first is not None:
    yield first
    first=next(seq,None)
    if time.monotonic()>=deadline: break
  time.sleep(.016)
def main():
 log=WORK/'micro.jsonl'
 completed={(r['width'],r['run'],r['arm']) for r in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
 widths=[1,30,60,120,121,240,480,960,4096,16384,65536,131072,262144,1000000]
 arms=['original','inplace','horner','read','price','compare']
 plan=[]
 for w in widths:
  l=(w+29)//30
  for i in range(7):
   for arm in arms[i%len(arms):]+arms[:i%len(arms)]:
    if (w,i,arm) in completed:continue
    count=max(1,min(20000,100000000//(max(1,l)**2)))
    if arm in ('price','compare'):count=max(count,20000 if arm=='price' else max(5,1000000//max(1,l)))
    plan.append((w,i,arm,count))
 # Bound high-cost child by separate lock acquisition; for short children simple batches as above.
 with log.open('a',buffering=1) as f:
  # One width / one group distinction: all small <= 16384 grouped, larger one per lock.
  for w,i,arm,count in batches([x for x in plan if x[0]<=16384 or x[2] in ('price','compare')]):
   status,body,err=capture([str(BIN),'bench',arm,str(w),str(count)],timeout=4.8)
   row=dict(width=w,run=i,arm=arm,repetitions=count,**status,result=body.decode().strip(),stderr=err.decode(errors='replace'))
   f.write(json.dumps(row)+'\n')
  for w,i,arm,count in [x for x in plan if x[0]>16384 and x[2] not in ('price','compare')]:
   if (WORK/'STOP_AFTER_GROUP').exists(): raise SystemExit('stop requested at checkpoint')
   with LOCK.open('ab') as l:
    fcntl.flock(l,fcntl.LOCK_EX)
    status,body,err=capture([str(BIN),'bench',arm,str(w),str(count)],timeout=4.8)
   f.write(json.dumps(dict(width=w,run=i,arm=arm,repetitions=count,**status,result=body.decode().strip(),stderr=err.decode(errors='replace')))+'\n')
   time.sleep(.016)
if __name__=='__main__':main()
