"""Frozen exact family frontier probes; bounded model, separate native bank."""
from model import *
from fixtures import hamming,certificate,strong_evidence
import signal,time
PROBES={};NATIVE={}
def alarm(s,f):raise TimeoutError('model per-probe deadline')
signal.signal(signal.SIGALRM,alarm)
def make(family,size,mode):
 if family=='hamming':
  n,G,H=hamming(size);d=3
  if mode==0:x=certificate(n,G,0)
  else:
   a=(1,)+(0,)*(len(G)-1);assert sum(G[0])==3
   x=n,G,d,2,(a,G[0]),strong_evidence(n,G,d,1,H)
 else:
  n=size;G=((1,)*n,);x=n,G,n,0,((1,),G[0]),((0,)*n,G[0])
 return x,n

def probe(family,size,mode):
 k=f'{family}-{size}-{mode}'
 if k in PROBES:return PROBES[k]
 t=time.monotonic();signal.alarm(20)
 try:
  x,n=make(family,size,mode);r=dict(key=k,input=pack(x),expected=mode,cohort='scale',code=family,family=family,n=n,size=size)
  ans=model_one(r);assert ans['status']!='MODEL_RETURN' or ans['match'];signal.alarm(0)
  if ans['status']=='MODEL_RETURN':NATIVE[k]=ans
  q=dict(ans);q.pop('input');q.pop('rows',None);q.pop('bound',None);q.pop('out',None)
 except (TimeoutError,MemoryError,RecursionError) as ex:q=dict(key=k,family=family,size=size,mode=mode,status='MODEL_RESOURCE_CAP',reason=type(ex).__name__)
 finally:signal.alarm(0)
 q['seconds']=round(time.monotonic()-t,6);q['mode']=mode;PROBES[k]=q
 with (P/'SCALE-PROBES.jsonl').open('a') as f:f.write(compact(q)+'\n')
 print(k,q['status'],q.get('W',q.get('W_lower')),q['seconds'],flush=True);return q

def main():
 assert not (P/'SCALE-PROBES.jsonl').exists()
 hs=[probe('hamming',s,0) for s in range(2,5)]+[probe('hamming',s,2) for s in range(2,10)]
 hsum={}
 for mode,hi in ((0,4),(2,9)):
  H=[r for r in hs if r['mode']==mode];good=[r['size'] for r in H if r['status']=='MODEL_RETURN'];best=max(good,default=None)
  proven=best is not None and all(r['status']=='MODEL_WORK_CAP' for r in H if r['size']>best)
  hsum[str(mode)]=dict(best=best,exact=proven,excluded_ge=hi+1)
 R=[probe('repetition',1<<j,0) for j in range(17)]
 good=[r['size'] for r in R if r['status']=='MODEL_RETURN'];best=max(good,default=None);exact=False;upper=None
 if best is not None:
  hi=min(2*best-1,71942);lo=best;H=probe('repetition',hi,0);unresolved=False
  if H['status']=='MODEL_RETURN':lo=hi;upper=hi+1
  elif H['status']=='MODEL_WORK_CAP':
   while hi-lo>1:
    mid=(hi+lo)//2;Q=probe('repetition',mid,0)
    if Q['status']=='MODEL_RETURN':lo=mid
    elif Q['status']=='MODEL_WORK_CAP':hi=mid
    else:unresolved=True;break
   upper=hi
  else:unresolved=True
  exact=not unresolved and all(r['status']=='MODEL_WORK_CAP' for r in R if r['size']>best)
  best=lo
 # Retain only the predetermined native rows, not giant candidates.
 chosen=[]
 for k,r in NATIVE.items():
  if r['family']=='hamming' and (r['size']<=6 or r['expected']==2 and r['size']==hsum['2']['best']) or r['family']=='repetition' and (r['size'] in (16,32,64,128) or r['size']==best):chosen.append(r)
 (P/'SCALE-NATIVE.jsonl').write_text(''.join(compact(r)+'\n' for r in chosen))
 S=dict(hamming=hsum,repetition=dict(best=best,upper=upper,exact=exact,excluded_ge=71943),native_keys=[r['key'] for r in chosen],probes=len(PROBES))
 (P/'SCALE-SUMMARY.json').write_bytes(encode(S));print(compact(S),flush=True)
if __name__=='__main__':main()
