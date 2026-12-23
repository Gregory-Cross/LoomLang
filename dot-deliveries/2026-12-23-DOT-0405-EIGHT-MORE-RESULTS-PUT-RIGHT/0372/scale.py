"""Frozen proper tic-tac-toe subgames and forced path frontier, exact model."""
from model import *
from fixtures import ttt,certificate,chain,independent,labels_independent
import signal,time
PROBES={};NATIVE={};TTT=[]
def alarm(s,f):raise TimeoutError('per-probe20s')
signal.signal(signal.SIGALRM,alarm)
def measure(r):
 t=time.monotonic();signal.alarm(20)
 try:q=one(r)
 except (TimeoutError,MemoryError,RecursionError) as ex:q=dict(r,status='MODEL_RESOURCE_CAP',reason=type(ex).__name__,seconds=round(time.monotonic()-t,6))
 finally:signal.alarm(0)
 return q

def probe(n):
 if n in PROBES:return PROBES[n]
 R=chain(n);C=tuple((1,i,n if i==0 else 0) for i in range(n));x=R,C,n-1,1;assert labels_independent(R)==(1,)*n
 q=measure(dict(key=f'path-{n}',input=pack(x),expected=1,cohort='scale',n=n,m=n-1))
 if q['status']=='MODEL_RETURN' and (n in (16,32,64,128) or n>=2048):NATIVE[n]=q
 s=dict(q);s.pop('input');s.pop('rows',None);s.pop('bound',None);PROBES[n]=s
 with (P/'SCALE-PROBES.jsonl').open('a') as f:f.write(compact(s)+'\n')
 print(s['key'],s['status'],s.get('W',s.get('W_lower')),s.get('walk_count'),s.get('seconds'),flush=True);return s

def main():
 assert not (P/'SCALE-PROBES.jsonl').exists()
 boards=[(f'ttt-first-{x}',tuple(1 if i==x else 0 for i in range(9)),2,True) for x in (0,1,4)]+[('ttt-prefix3',(1,2,1,0,0,0,0,0,0),2,False),('ttt-prefix4',(1,2,1,2,0,0,0,0,0),1,False)]
 with (P/'TTT-PREDICTIONS.jsonl').open('x') as f:
  for key,b,u,first in boards:
   R,X=ttt(b,u);x=certificate(R);assert independent(x)==x[-1];assert not first or x[-1]==3
   q=measure(dict(key=key,input=pack(x),expected=x[-1],cohort='ttt-supplement',n=len(R),m=sum(len(row[2]) for row in R),board=b,owner=u));s=dict(q);s.pop('input');s.pop('rows',None);s.pop('bound',None);TTT.append(s);f.write(compact(q)+'\n');f.flush();print(key,s['n'],s['m'],s['status'],s.get('W',s.get('W_lower')),s['expected'],flush=True)
 maxn=max(s['n'] for s in TTT if '-first-' in s['key']);exact_ttt=any(s['n']==maxn and s['status']=='MODEL_RETURN' for s in TTT if '-first-' in s['key'])
 R=[probe(1<<j) for j in range(14)];lo=max(s['n'] for s in R if s['status']=='MODEL_RETURN');hi=min(2*lo-1,11111);highest=lo;H=probe(hi);exact=all(s['status'] in ('MODEL_WORK_CAP','ADMISSION_BOUND') for s in R if s['n']>lo)
 if H['status']=='MODEL_RETURN':lo=hi;upper=hi+1
 elif H['status'] in ('MODEL_WORK_CAP','ADMISSION_BOUND'):
  while hi-lo>1:
   mid=(lo+hi)//2;s=probe(mid)
   if s['status']=='MODEL_RETURN':lo=mid
   elif s['status'] in ('MODEL_WORK_CAP','ADMISSION_BOUND'):hi=mid
   else:exact=False;break
  upper=hi
 else:exact=False;upper=hi
 if lo not in NATIVE:
  q=measure(dict(key=f'path-{lo}',input=pack((chain(lo),tuple((1,i,lo if i==0 else 0) for i in range(lo)),lo-1,1)),expected=1,cohort='scale',n=lo,m=lo-1));assert q['status']=='MODEL_RETURN';NATIVE[lo]=q
 chosen=[r for n,r in sorted(NATIVE.items()) if n in (16,32,64,128,lo)];(P/'SCALE-NATIVE.jsonl').write_text(''.join(compact(r)+'\n' for r in chosen));S=dict(path=dict(best=lo,upper=upper,exact=exact,highest_width_start=highest,admission_excluded_ge=11112,probes=len(PROBES),native=[r['n'] for r in chosen]),ttt=dict(max_first_positions=maxn,exact_max_nonempty_by_positions=exact_ttt,rows=TTT));(P/'SCALE-SUMMARY.json').write_bytes(encode(S));print('path',S['path'],'ttt maximum first',maxn,exact_ttt,flush=True)
if __name__=='__main__':main()
