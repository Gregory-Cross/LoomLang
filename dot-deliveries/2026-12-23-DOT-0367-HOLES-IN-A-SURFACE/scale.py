"""Exact canonical edgeless price probes with tail-only interpreter trampoline."""
from checker import *
from model import one
import signal,time
# The only recursive calls to these three helpers occur in tail branches. Return a marker
# rather than creating a Python frame; ordinary call debit already paid by Meter.eval.
@dataclass(frozen=True)
class Tail:
 args:tuple
class TailMeter(Meter):
 def __init__(self,d,cap):super().__init__(d,cap);self.active=set()
 def call(self,n,args):
  if n not in ('fshape','forestscan','rootcount'):return super().call(n,args)
  if n in self.active:return Tail(tuple(args))
  self.active.add(n)
  try:
   while True:
    q=super().call(n,args)
    if not isinstance(q,Tail):return q
    args=q.args
  finally:self.active.remove(n)

def root(n):
 res=(0,0,(),(),(),(),(),(),(),());return (n,(),(),tuple((i,0,0) for i in range(n)),(),(),(),res,(n,0,0,()))
def visits(d):
 memo={}
 def count(k):
  if k not in memo:
   a=d['pool'][k];memo[k]=1 if type(a)==int else 1+sum(count(x) for x in a[1]) if a[0]=='tuple' else 1+count(a[4])
  return memo[k]
 return count(d['admissions']['input'])+sum(count(s[1]) for v in d['program']['definitions'].values() for s in v['sites'].values() if s[0]=='literal')
def make(n):
 x=root(n);key=f'edgeless-{n}';d=document(x,key,{'W':10**7,'C':10**9});u=visits(d);row=dict(key=key,n=n,cohort='scale',input=pack(x),expected=pack(x[-1]),walk_count=u)
 if u>100000:return dict(row,status='ADMISSION_BOUND'),d
 m=TailMeter(d,10**7)
 try:
  a=m.run();assert a==Case('homology',0,x[-1]);d['grant']={'W':m.W,'C':m.C};b=encode(d);return dict(row,status='MODEL_RETURN',result=show(a),W=m.W,C=m.C,E=m.E,rows=m.rows,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)),d
 except WorkCap as exc:
  W,C,E,row0,w,c=exc.args[0];return dict(row,status='WORK_CAP',prefix_W=W,prefix_C=C,E=E,next_row=row0,next_quote=[w,c],W_lower=W+w),d

def alarm(s,f):raise TimeoutError('model deadline')
signal.signal(signal.SIGALRM,alarm);PROBES={};NATIVE={}
def probe(n):
 if n in PROBES:return PROBES[n]
 t=time.monotonic();signal.alarm(20)
 try:
  q,d=make(n)
  if n in (0,1,2,4,8,16,32,64,128):
   m=Meter(d,10**7);a=m.run();assert show(a)==q['result'] and (m.W,m.C,m.E,m.rows)==(q['W'],q['C'],q['E'],q['rows']);q['trampoline_same']=True
  if q['status']=='MODEL_RETURN' and (n in (16,32,64,128) or n>=4096):NATIVE[n]=q
  q=dict(q);q.pop('input',None);q.pop('rows',None)
 except (TimeoutError,MemoryError,RecursionError) as exc:q=dict(n=n,status='RESOURCE_CAP',reason=type(exc).__name__)
 finally:signal.alarm(0)
 q['seconds']=round(time.monotonic()-t,6);PROBES[n]=q
 with (P/'SCALE-PROBES.jsonl').open('a') as f:f.write(json.dumps(q,ensure_ascii=False,separators=(',',':'))+'\n')
 print(n,q['status'],q.get('W',q.get('W_lower')),q.get('walk_count'),q['seconds'],flush=True);return q
if __name__=='__main__':
 assert not (P/'SCALE-PROBES.jsonl').exists();R=[probe(0)]+[probe(1<<j) for j in range(16)];lo=max(x['n'] for x in R if x['status']=='MODEL_RETURN');highest=lo;hi=min(2*lo-1,36231);H=probe(hi);exact=all(x['status'] in ('WORK_CAP','ADMISSION_BOUND') for x in R if x['n']>lo)
 if H['status']=='MODEL_RETURN':lo=hi;upper=hi+1
 elif H['status'] in ('WORK_CAP','ADMISSION_BOUND'):
  while hi-lo>1:
   mid=(lo+hi)//2;q=probe(mid)
   if q['status']=='MODEL_RETURN':lo=mid
   elif q['status'] in ('WORK_CAP','ADMISSION_BOUND'):hi=mid
   else:exact=False;break
  upper=hi
 else:exact=False;upper=hi
 # If largest fitting n below4096, generate it exactly now under same model.
 if lo not in NATIVE:q,d=make(lo);assert q['status']=='MODEL_RETURN';NATIVE[lo]=q
 chosen=[r for n,r in sorted(NATIVE.items()) if n in (16,32,64,128,lo)]
 (P/'SCALE-NATIVE.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in chosen));S=dict(best=lo,upper=upper,exact=exact,highest_width_start=highest,analytic_excluded_ge=36232,probes=len(PROBES),native=[r['n'] for r in chosen]);(P/'SCALE-SUMMARY.json').write_bytes(encode(S));print(S,flush=True)
