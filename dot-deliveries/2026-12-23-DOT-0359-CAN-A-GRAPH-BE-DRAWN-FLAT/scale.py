"""Frozen scale probe and exact countV width-recurrence for isolates."""
from model import *
from fixtures import pack
from collections import Counter
def make(fam,n):
 if fam=='path':E=tuple((i,i+1) for i in range(n-1))
 elif fam=='cycle':assert n>=3;E=tuple((i,(i+1)%n) for i in range(n))
 else:assert fam=='isolates';E=()
 return dict(key=f'scale-{fam}-{n}',family=fam,n=n,cohort='scale',input=pack(make_rot(n,E)),expected='planar')
def Kwidth(a,b):
 q=bits(2*(a+b+2));return a+b+4+4*q+(2*max(a,b) if a==b else 0)
def K(a,b):return Kwidth(bits(a),bits(b))
def AP(x,y):
 a,b=bits(x),bits(y);m=max(a,b);q=bits(2*(a+b+2));return a+b+3*(m+1)+4*q
def countV_common(n):
 hist=Counter(bits(i) for i in range(n))
 W=sum(22+bits(i)+K(i,n)+AP(i,1) for i in range(n))+1+AP(0,1)+3+K(n,n)
 C=sum(4+bits(i+1) for i in range(n))+3
 E=22*n+6
 return W,C,E,hist
class IsolateMeter(PaperModel):
 def invoke(self,d,args):
  if d=='countV':
   A,n,rt,i,c=args;assert i==c==0 and 0<=rt<n
   if not hasattr(self,'cv'):
    assert A==tuple((j,0,0) for j in range(n));self.cv=countV_common(n)
   W,C,E,hs=self.cv;self.w+=W+sum(z*Kwidth(h,bits(rt)) for h,z in hs.items());self.c+=C;self.count+=E
   return 1
  return super().invoke(d,args)
def fast_isolate(n):
 r=make('isolates',n);x=unpack(r['input']);d=document(x,r['key'],{'W':10**9,'C':10**9});m=IsolateMeter(d);a=m.run()
 assert conclusion(a)=='planar'
 b=bounds(x);assert m.w<=b['W_upper'] and m.c<=b['C_upper'] and m.count<=b['event_upper']
 return dict(key=r['key'],family='isolates',n=n,status='ANALYTIC_RETURN',W=m.w,C=m.c,E=m.count,within10M=m.w<=10**7,root_sha256=sha(compact(value_json(x)).encode()))
def main():
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('model time cap')))
 def timer_model(fam,n):
  r=make(fam,n);t=time.monotonic()
  try:
   signal.alarm(20);x=model_one(r,10**7);assert x['status']!='MODEL_RETURN' or x['match']
  except TimeoutError:x=dict(key=r['key'],family=fam,n=n,status='MODEL_TIME_CAP')
  except (RecursionError,MemoryError) as ex:x=dict(key=r['key'],family=fam,n=n,status='MODEL_RESOURCE_CAP',reason=type(ex).__name__)
  finally:signal.alarm(0)
  x['seconds']=round(time.monotonic()-t,6);return x
 # Validate fast recurrence on complete model sizes with generous W.
 for n in list(range(1,17))+[32,64,128]:
  fast=fast_isolate(n);m=model_one(make('isolates',n))
  assert (fast['W'],fast['C'],fast['E'])==(m['W'],m['C'],m['E']),(n,fast,m['W'],m['C'],m['E'])
 print('exact countV width recurrence confirmed on 19 full graph sizes',flush=True)
 iso=[fast_isolate(n) for n in range(1,378)]
 fitting=[x for x in iso if x['within10M']];best=max(fitting,key=lambda x:x['n']);hi=best['n']+1
 print('isolates exhaustive maximum',best,'next n',hi,flush=True)
 (P/'ISOLATE-ALL.jsonl').write_text(''.join(compact(x)+'\n' for x in iso))
 allrows=[];native=[];summ={}
 def process(fam,n,probe):
  r=timer_model(fam,n);r['probe']=probe;allrows.append({k:v for k,v in r.items() if k!='input'})
  print(fam,n,probe,r['status'],r.get('W',r.get('W_lower')),r['seconds'],flush=True);return r
 r=process('isolates',best['n'],'exact-frontier');assert r['status']=='MODEL_RETURN' and [r[k] for k in ('W','C','E')]==[best[k] for k in ('W','C','E')];native.append(r)
 r=process('isolates',hi,'adjacent');assert r['status']=='MODEL_WORK_CAP'
 summ['isolates']=dict(best=best['n'],over=hi,global_family_max=True)
 for fam in ('path','cycle'):
  lo=0;hi=None;seen={}
  def probe(n,why):
   if n not in seen:seen[n]=process(fam,n,why)
   return seen[n]
  for n in [16,32,64,128,256,512,1024,2048,4096,8192,16384]:
   x=probe(n,'geometric')
   if x['status']=='MODEL_RETURN':lo=n
   elif x['status']=='MODEL_WORK_CAP':hi=n;break
   else:break
  if hi is not None:
   while hi-lo>1:
    n=(hi+lo)//2;x=probe(n,'bisection')
    if x['status']=='MODEL_RETURN':lo=n
    elif x['status']=='MODEL_WORK_CAP':hi=n
    else:break
   for n in sorted({hi+1,hi+2,hi+4,hi+8,2*hi}):
    if n<=12788:probe(n,'beyond')
  if lo:
   best=max((x for x in seen.values() if x['status']=='MODEL_RETURN'),key=lambda x:x['n'])
   native.append(best);lo=best['n']
  summ[fam]=dict(best=lo,over=hi,global_family_max=False,proved_vertex_ceiling=12788 if fam=='path' else 12787)
  for n in (16,32,64,128):
   x=probe(n,'native-moderate')
   if x['status']=='MODEL_RETURN':native.append(x)
 for n in (16,32,64,128):
  x=process('isolates',n,'native-moderate')
  if x['status']=='MODEL_RETURN':native.append(x)
 distinct={x['key']:x for x in native}
 (P/'SCALE-PROBES.jsonl').write_text(''.join(compact(x)+'\n' for x in allrows))
 (P/'SCALE-NATIVE.jsonl').write_text(''.join(compact(x)+'\n' for x in distinct.values()))
 (P/'SCALE-SUMMARY.json').write_bytes(rawdoc(summ))
 print('scale summary',summ,'native planned',len(distinct),flush=True)
if __name__=='__main__':main()
