from run_common import *
sys.set_int_max_str_digits(0)
log=WORK/'micro.jsonl'
done={(r['width'],r['arm'],r['rep']) for r in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
arms=['r0','r1','r2','nat1','nat2','p0','p1','p2','writer','pc0','pc2']
plan=[]
for w in [1,30,60,120,512,4096,16384,65536,131072,262144,1000000]:
 l=(w+29)//30;regular=min(20000,max(1,100000000//l**2));old=min(100,max(1,500000//l**2))
 for i in range(7):
  for arm in arms[i%len(arms):]+arms[:i%len(arms)]:
   if (w,arm,i) not in done:plan.append((w,arm,i,old if arm in ('r0','p0','pc0') else regular))
def run(it):
 w,arm,i,count=it
 d=(str((1<<w)-1)+'\n').encode() if arm.startswith('r') or arm.startswith('nat') else None
 st,b,e=capture([str(BIN),'bench',arm,str(w),str(count)],d)
 return dict(width=w,arm=arm,rep=i,reps=count,**st,time=b.decode(errors='replace').strip(),stderr=e.decode(errors='replace'))
with log.open('a',buffering=1) as logf:
 for x in groups([x for x in plan if x[0]<=16384]):
  logf.write(json.dumps(run(x))+'\n')
 for x in [x for x in plan if x[0]>16384]:
  if (WORK/'STOP_AFTER_GROUP').exists():raise SystemExit('checkpoint')
  with LOCK.open('ab') as lk:
   fcntl.flock(lk,fcntl.LOCK_EX);row=run(x)
  logf.write(json.dumps(row)+'\n');time.sleep(.015)
