import sys,time,json,fcntl
from run_micro import WORK,LOCK,capture
sys.set_int_max_str_digits(0)
out=WORK/'coremicro.jsonl'
with out.open('a',buffering=1) as f:
 for w in (512,4096,16384,65536,131072):
  text=(str((1<<w)-1)+'\n').encode()
  for i in range(3):
   for arm in (['read','pack'] if i%2==0 else ['pack','read']):
    if (WORK/'STOP_AFTER_GROUP').exists():raise SystemExit('checkpoint')
    with LOCK.open('ab') as l:
     fcntl.flock(l,fcntl.LOCK_EX)
     st,b,e=capture([str(WORK/'coremicro/corebench'),arm,str(w)],text,timeout=4.8)
    f.write(json.dumps(dict(width=w,run=i,arm=arm,**st,result=b.decode().strip(),stderr=e.decode(errors='replace')))+'\n')
    time.sleep(.016)
