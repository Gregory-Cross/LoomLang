"""Frozen model and independent exact rational alternative algorithms."""
from candidate import make,Model,enc
from fractions import Fraction as F
from math import isqrt
import sys, pathlib, hashlib, json, resource, collections
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
sys.setrecursionlimit(30000)
D=pathlib.Path(__file__).resolve().parent
class Meter(Model):
 def __init__(self,*a,**kw):
  super().__init__(*a,**kw);self.rowW=collections.Counter();self.rowC=collections.Counter()
 def pay(self,row,w,c,forms=0,delta=0):
  super().pay(row,w,c,forms,delta);self.rowW[row]+=w;self.rowC[row]+=c
def atan2(q,tol):
 sum=F(0);k=0
 while True:
  a=F((-1)**k,(2*k+1)*q**(2*k+1))
  if abs(a)<tol:return min(sum,sum+a),max(sum,sum+a)
  sum+=a;k+=1
def log2pair(q,tol):
 su=F(0);k=0
 while True:
  a=F(2,(2*k+1)*q**(2*k+1))
  if a<tol:return su,su+a*F(q*q,q*q-1)
  su+=a;k+=1
def ehalf(tol):
 su=F(0);a=F(1);k=0
 while a>=tol:
  su+=a;k+=1;a/=2*k
 return su,su+2*a
def alt(kind,S):
 tol=F(1,S*100)
 if kind in ('sqrt2','phi'):
  n=isqrt((2 if kind=='sqrt2' else 5)*S*S);lo,hi=F(n,S),F(n+1,S)
  if kind=='phi':return (1+lo)/2,(1+hi)/2
  return lo,hi
 if kind=='pi':
  a,b=atan2(2,tol);c,d=atan2(3,tol);return 4*(a+c),4*(b+d)
 if kind=='log2':
  a,b=log2pair(5,tol);c,d=log2pair(7,tol);return a+c,b+d
 a,b=ehalf(tol);return a*a,b*b
def floor(x):return x.numerator//x.denominator
def digits(n,d):return str(n//10**d)+'.'+str(n%10**d).zfill(d)
def run_case(kind,d,data):
 doc=make(kind).document(data,kind+str(d)); doc['batch']='DOT0444'
 m=Meter(doc,cap=2_000_000,secs=30);r=m.run();r.update(kind=kind,digits=d,rowW=dict(m.rowW),rowC=dict(m.rowC))
 if r['status']=='RETURN':
  doc['grant']={'W':r['W'],'C':r['C']}
 b=enc(doc);r['start_sha256']=hashlib.sha256(b).hexdigest()
 (D/'starts'/f'{kind}{d}.json').write_bytes(b)
 return r
def main():
 (D/'starts').mkdir(exist_ok=True)
 with (D/'RESULTS.jsonl').open('w',buffering=1) as o:
  for d in (25,50,100,200):
   S=2**(4*(d+12));M=10**d
   for kind in ('sqrt2','pi','log2','e','phi'):
    r=run_case(kind,d,[S,M]);assert r['status']=='RETURN',r
    flag,l,h,x,y=r['result'];a,b=alt(kind,S);r['alternative_floors']=[floor(a*M),floor(b*M)]
    assert flag==1 and x==y==floor(a*M)==floor(b*M)
    assert F(l,S)<=b and a<=F(h,S) # overlap; independent bounds both contain exact value by proofs
    r['printed']=digits(x,d);r['scale']=S;r['width_units']=h-l
    o.write(enc(r).decode());print(kind,d,r['W'],r['C'],r['events'],r['printed'],flush=True)
   for kind in ('sqrt2','phi'):
    n=isqrt((2 if kind=='sqrt2' else 5)*S*S)
    r=run_case('check_'+kind,d,[S,M,n,n+1]);assert r['status']=='RETURN' and r['result'][0]==1
    o.write(enc(r).decode());print('check_'+kind,d,r['W'],r['C'],r['events'],flush=True)
  for kind,d,data,expected in [('check_sqrt2',3,[4096,1000,5792,5793],1),('check_sqrt2',3003,[4096,1000,5792,5796],0),('check_sqrt2',3004,[4096,1000,5793,5796],2)]:
   r=run_case(kind,d,data);assert r['result'][0]==expected;r['case_data']=data;o.write(enc(r).decode());print('control',r['result'],flush=True)
  r=run_case('library',0,[[1,3],[2,5],16,[5,6],[6,7]])
  assert r['result']==((11,15),(2,15),(1,(5,6)),(5,6),(11,13),(0,0),(1,3),(1,(11,16))),r
  o.write(enc(r).decode());print('library',r['result'],flush=True)
if __name__=='__main__':main()
