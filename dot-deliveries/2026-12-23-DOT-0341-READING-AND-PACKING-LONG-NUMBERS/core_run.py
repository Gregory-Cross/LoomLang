from run_common import *
sys.set_int_max_str_digits(0)
def main(tag):
 log=WORK/'core-timing.jsonl';done={(x['tag'],x['arm'],x['width'],x['rep']) for x in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
 plan=[]
 for w in [1,30,512,4096,16384,65536,131072]:
  nreps=7 if w<=30 else 3
  count=20000 if w<=30 else 20 if w==512 else 3 if w==4096 else 1
  for i in range(nreps):
   for arm in (['read','pack'] if i%2==0 else ['pack','read']):
    if (tag,arm,w,i) not in done:plan.append((arm,w,i,count))
 def one(it):
  arm,w,i,count=it;txt=(str((1<<w)-1)+'\n').encode()
  st,b,e=capture([str(WORK/f'{tag}-corebench/corebench'),arm,str(w),str(count)],txt)
  return dict(tag=tag,width=w,rep=i,arm=arm,reps=count,**st,time=b.decode(errors='replace').strip(),stderr=e.decode(errors='replace'))
 with log.open('a',buffering=1) as f:
  for it in groups([x for x in plan if x[1]<=4096]):f.write(json.dumps(one(it))+'\n')
  for it in [x for x in plan if x[1]>4096]:
   if (WORK/'STOP_AFTER_GROUP').exists():raise SystemExit('checkpoint')
   with LOCK.open('ab') as l:
    fcntl.flock(l,fcntl.LOCK_EX);row=one(it)
   f.write(json.dumps(row)+'\n');time.sleep(.015)
if __name__=='__main__':main(sys.argv[1])
