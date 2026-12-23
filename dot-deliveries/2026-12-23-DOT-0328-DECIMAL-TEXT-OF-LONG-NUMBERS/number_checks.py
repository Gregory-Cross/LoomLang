"""Exact population generation and comparison. Original/candidates operate on immutable raw limbs."""
from pathlib import Path
import hashlib,json,os,sys,random,time,subprocess,fcntl
from run_micro import WORK,LOCK,BIN,capture,batches
from collections import defaultdict
def sha(b):return hashlib.sha256(b).hexdigest()
seed=32820261223
rng=random.Random(seed)
def controls():
 idx=0
 for base in [2,10]:
  for k in range(1,1001):
   for off in (-2,-1,0,1,2):
    yield f'A-{idx:05}',base**k+off,dict(base=base,k=k,offset=off)
    idx+=1
 widths=[2+(8192-2)*i//159 for i in range(160)]+[10000+(100000-10000)*i//31 for i in range(32)]+[125000,175000,225000,250000,500000,500001,999999,1000000]
 for i,w in enumerate(widths):
  if i%4==0:n=1<<(w-1);kind='power-of-two'
  elif i%4==1:n=(1<<w)-1;kind='all-ones'
  elif i%4==2:n=(1<<(w-1)) | (1<<(w//3)) | 1;kind='sparse-interior'
  else:n=(1<<(w-1)) | rng.getrandbits(w-1);kind='random'
  yield f'B-{i:03}',n,dict(width=w,pattern=kind)
def rawlimbs(n):
 # Byte packing direct from little-endian bytes avoids repeated shrinking large ints.
 raw=n.to_bytes((n.bit_length()+7)//8,'little')
 limbs=[]; hold=0;bits=0
 for b in raw:
  hold|=b<<bits;bits+=8
  if bits>=30:
   limbs.append(hold&((1<<30)-1));hold>>=30;bits-=30
 if hold:limbs.append(hold)
 while limbs and limbs[-1]==0:limbs.pop()
 return ','.join(map(str,limbs)).encode()
def oracle():
 # Independent standard Python exact integer conversion on binary hex input.
 sys.set_int_max_str_digits(0)
 for s in sys.stdin:
  print(str(int(s,16)),flush=True)
def main():
 all_rows=list(controls()); assert len(all_rows)==10200
 log=WORK/'numbers.jsonl'
 done=set()
 if log.exists():done={r['id'] for r in map(json.loads,log.read_text().splitlines())}
 small=[x for x in all_rows[:10000] if x[0] not in done]
 wide=[x for x in all_rows[10000:] if x[0] not in done]
 # Keep logs compact with raw hex and text SHA; generator fixed, Python oracle exact.
 groups=[small[i:i+40] for i in range(0,len(small),40)]+[wide[i:i+4] for i in range(0,min(192,len(wide)),4)]
 # wide groups after resume must classify by true width not offset.
 groups=[small[i:i+40] for i in range(0,len(small),40)] + [[x] for x in wide]
 def run_group(group):
  payload=b''.join(rawlimbs(n)+b'\n' for _,n,_ in group)
  pydata=b''.join(format(n,'x').encode()+b'\n' for _,n,_ in group)
  args=[('oracle',[sys.executable,'-B',__file__,'oracle'],pydata)] + [(arm,[str(BIN),'text',arm],payload) for arm in ['original','inplace','horner']]
  statuses={}; values={}
  for arm,argv,data in args:
   st,body,err=capture(argv,data,timeout=4.8)
   lines=body.splitlines()
   statuses[arm]=dict(st,stderr=err.decode(errors='replace')[:300],body_bytes=len(body),body_sha256=sha(body),complete_lines=len(lines))
   if st['exit']==0 and st['capped'] is None and not err and len(lines)==len(group): values[arm]=lines
  for i,(id,n,meta) in enumerate(group):
   row=dict(id=id,width=max(1,n.bit_length()),metadata=meta,raw_hex_sha256=sha(format(n,'x').encode()),cases={})
   for arm,st in statuses.items():
    if arm not in values: row['cases'][arm]=dict(st,complete=False);continue
    b=values[arm][i]; orig=values.get('oracle')
    row['cases'][arm]=dict(st,complete=True,decimal_bytes=len(b),decimal_sha256=sha(b),equals_oracle=(b==orig[i] if orig is not None else None))
   yield row
 with log.open('a',buffering=1) as f:
  # short groups share bounded native slot; long calls independently reacquire.
  short=[g for g in groups if max(n.bit_length() for _,n,_ in g)<=14000]
  long=[g for g in groups if max(n.bit_length() for _,n,_ in g)>14000]
  for group in batches(short):
   for row in run_group(group):f.write(json.dumps(row,separators=(',',':'))+'\n')
  for group in long:
   if (WORK/'STOP_AFTER_GROUP').exists():raise SystemExit('checkpoint')
   # separately lock each arm to avoid monopolizing for 4* timeout.
   # run_group uses capture; rebind local capture to slot guarded adapter for long only.
   # No call in flight between arms.
   global capture
   real=capture
   def per_arm(*args,**kwargs):
    with LOCK.open('ab') as l:
     fcntl.flock(l,fcntl.LOCK_EX); r=real(*args,**kwargs)
    time.sleep(.016);return r
   capture=per_arm
   try:
    for row in run_group(group): f.write(json.dumps(row,separators=(',',':'))+'\n')
   finally:capture=real
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='oracle':oracle()
 else:main()
