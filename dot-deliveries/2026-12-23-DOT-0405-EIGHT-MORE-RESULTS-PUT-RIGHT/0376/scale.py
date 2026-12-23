"""All non-excluded A_n sizes; exact zero-term trace cache only in host model."""
import model,checker
from model import *
from fixtures import An,cert,independent
from collections import Counter
import signal,time
BASE=Meter
builtins_all=all
class CacheMeter(BASE):
 def __init__(self,d,cap):super().__init__(d,cap);self.cached=None;self.record=None
 def pay(self,row,w,c):
  super().pay(row,w,c)
  if self.record is not None:self.record.append((row,w,c))
 def call(self,n,args):
  if n!='term3' or args[0]!=z(0):return super().call(n,args)
  if self.cached is None:
   self.record=[]
   try:a=super().call(n,args);assert a==args[3];rows=self.record
   finally:self.record=None
   W=sum(w for _,w,c in rows);C=sum(c for _,w,c in rows);E=len(rows);rc=Counter(r for r,w,c in rows);self.cached=(rows,W,C,E,rc);return a
  rows,W,C,E,rc=self.cached
  if self.W+W>self.cap:
   for r,w,c in rows:super().pay(r,w,c)
   raise AssertionError('unreachable full zero term')
  self.W+=W;self.C+=C;self.E+=E
  for r,k in rc.items():self.rows[r]=self.rows.get(r,0)+k
  return args[3]

def alarm(s,f):raise TimeoutError('scale probe20s')
signal.signal(signal.SIGALRM,alarm)
def mk(n):
 x=cert(An(n));assert independent(x)==0;return dict(key=f'An-{n}',input=pack(x),expected=0,cohort='scale',n=n)
def measured(r):
 t=time.monotonic();signal.alarm(20)
 try:q=model.one(r)
 except(TimeoutError,MemoryError,RecursionError) as ex:q=dict(r,status='RESOURCE_CAP',reason=type(ex).__name__,seconds=round(time.monotonic()-t,6))
 finally:signal.alarm(0)
 return q
if __name__=='__main__':
 assert not (P/'SCALE-PROBES.jsonl').exists();controls=[]
 for n in (2,4,8):
  r=mk(n);model.Meter=BASE;a=measured(r);model.Meter=CacheMeter;b=measured(r);aa=dict(a);bb=dict(b);aa.pop('seconds',None);bb.pop('seconds',None);assert aa==bb,(n,aa,bb);controls.append(dict(n=n,W=a['W'],C=a['C'],E=a['E'],same=True,ordinary_s=a['seconds'],cached_s=b['seconds']))
 (P/'CACHE-CONTROLS.json').write_bytes(encode(controls));model.Meter=CacheMeter
 all={};chosen={};best=None
 with (P/'SCALE-PROBES.jsonl').open('x') as f:
  for n in range(1,39):
   r=mk(n);q=measured(r);p=dict(q);p.pop('input');p.pop('rows',None);all[n]=p;f.write(encode(p).decode());f.flush();print(n,q['status'],q.get('W',q.get('W_lower')),q.get('seconds'),flush=True)
   if q['status']=='MODEL_RETURN':
    best=n;chosen[n]=q
 assert best is not None;exact=all.get(best,{}).get('status')=='MODEL_RETURN' and builtins_all(s['status'] in ('MODEL_WORK_CAP','ADMISSION_BOUND') for n,s in all.items() if n>best)
 X=[r for n,r in sorted(chosen.items()) if n in (2,4,8,16,best)];(P/'SCALE-NATIVE.jsonl').write_text(''.join(encode(r).decode() for r in X));S=dict(best=best,exact=exact,analytic_excluded_ge=39,analytic_lower_39=154*39**3+23*39*(39-1)**2,probes=len(all),native=[r['n'] for r in X]);(P/'SCALE-SUMMARY.json').write_bytes(encode(S));print(S,flush=True)
