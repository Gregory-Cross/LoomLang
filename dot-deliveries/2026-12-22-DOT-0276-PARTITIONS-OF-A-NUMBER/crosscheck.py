"""Independent post-run paper cross-check of tariff totals and static docs.
No import of make_model.py or generated code; no evaluator or native run.
Uses row lists/independent block recurrence, algebraic quote equations instead
of the site interpreter. These checks were additional to the frozen primary panel.
"""
from pathlib import Path
import json,hashlib,resource
HERE=Path(__file__).resolve().parent
def bit(x): return max(1,x.bit_length())
def qq(op,x,y):
 a=bit(x);b=bit(y);m=max(a,b);p=bit(2*(a+b+2))
 if op=='a':return a+b+3*(m+1)+4*p,bit(x+y)
 if op=='s':return a+b+a+2*(m+1)+4*p,bit(max(x-y,0))
 if op=='c':return a+b+4+4*p+(2*m if a==b else 0),2
 raise ValueError(op)
def plus(*vs):return sum(v[0] for v in vs),sum(v[1] for v in vs)
def times(k,v):return k*v[0],k*v[1]
def two(op,x,y):return plus((2,0),qq(op,x,y))
def over(x):return bit(x)+7,5
def rev(seq):return 2+sum(20+bit(x) for x in seq),5*len(seq)
def last(L):return 12*L+2,0
def zeros_cost(N):
 z=[plus(two('c',0,0),(1,0))]
 for j in range(1,N+1):z.append(plus(z[-1],two('c',j,0),two('s',j,1),(11,5)))
 return z
def armA(n):
 L=n+1;Z=zeros_cost(n);q=plus((8,0),over(1),Z[n]);row=[1]+[0]*n
 for k in range(1,n+1):
  cost=plus(two('c',k,n),two('a',k,1),(9,0),Z[k])
  new=[]
  for i,old in enumerate(row):
   if i>0 and i%k==0: cost=plus(cost,(9,0),rev(new[-k:]))
   lag=new[i-k] if i>=k else 0
   value=old+lag;new.append(value)
   cost=plus(cost,(41+2*bit(value),10),qq('a',old,lag))
  cost=plus(cost,(4,0),rev(new))
  q=plus(q,cost);row=new
 return row[-1],plus(q,two('c',n+1,n),(3,0),last(L))
def armB(n):
 q=(14,5);hist=[1]
 for i in range(1,n+1):
  cost=plus(two('c',i,n),two('a',i,1),(12,0))
  pos=neg=0;g=k=1;phase=sign=0
  for offset in range(1,i+1):
   cost=plus(cost,(6,0),two('a',offset,1),two('c',offset,g))
   if offset!=g:cost=plus(cost,(9,0));continue
   x=hist[i-offset]
   old=neg if sign else pos
   cost=plus(cost,times(2,two('c',sign,0)),(7,0),qq('a',old,x),two('c',phase,0))
   if sign:neg+=x
   else:pos+=x
   if phase==0:
    cost=plus(cost,(8,0),two('a',g,k));g+=k;phase=1
   else:
    nested=plus(two('a',k,k),(1,0),qq('a',2*k,1),(1,0),qq('a',g,2*k+1))
    cost=plus(cost,(6,0),nested,two('a',k,1),two('s',1,sign));g+=2*k+1;k+=1;phase=0;sign=1-sign
  value=pos-neg;assert value>=0;cost=plus(cost,(1,0),two('s',pos,neg),over(value));hist.append(value)
  q=plus(q,cost)
 return hist[-1],plus(q,two('c',n+1,n),(6,0))
def E_rev(L):return 11*L+2
def E_zeros(k):return 11*k+4
def countA(n):
 L=n+1;E=10+E_zeros(n)+6+(8*L+2)
 analyses=(n+1)+(n+1)+(L+1)
 for k in range(1,n+1):
  F=n//k
  E+=15+E_zeros(k)+24*L+F*(9+E_rev(k))+4+E_rev(L)
  analyses+=(k+1)+2*(L+F)+1+F*(k+1)+(L+1)
 lets=n*L
 return E,lets,2*analyses,E+lets+2*analyses+1
def countB(n):
 E=15+20*n;lets=0;analyses=n+2
 for i in range(1,n+1):
  a=sum(k*(3*k-1)//2<=i for k in range(1,i+1));b=sum(k*(3*k+1)//2<=i for k in range(1,i+1))
  E+=4+19*i+17*a+25*b;lets+=2*i+2*(a+b);analyses+=1+2*i+3*(a+b)
 return E,lets,2*analyses,E+lets+2*analyses+1

def distinct(n,limit=None):
 if n==0:yield ();return
 for p in range(min(n,n if limit is None else limit),0,-1):
  for rest in distinct(n-p,p-1):yield (p,)+rest

def franklin(a):
 if not a:return None
 r=len(a);s=a[-1];t=1
 while t<r and a[t-1]-a[t]==1:t+=1
 if s<=t:
  if s==r:return None
  return tuple(x+(j<s) for j,x in enumerate(a[:-1]))
 if t==r and s==r+1:return None
 return tuple(x-(j<t) for j,x in enumerate(a))+(t,)
def test_franklin():
 tests=0;exceptions=0
 for n in range(31):
  for a in distinct(n):
   b=franklin(a);tests+=1
   if b is None:
    exceptions+=1
    if a:
     r=len(a)
     assert n in (r*(3*r-1)//2,r*(3*r+1)//2)
     assert all(a[i]-a[i+1]==1 for i in range(r-1))
   else:
    assert sum(a)==sum(b) and all(x>y>0 for x,y in zip(b,b[1:])) and b[-1]>0
    assert abs(len(a)-len(b))==1 and franklin(b)==a
 return tests,exceptions

def audit_start(arm,row):
 b=(HERE/f'START-{arm}-30.json').read_bytes()
 assert len(b)<8_000_000 and b.endswith(b'\n') and b.count(b'\n')==1
 d=json.loads(b);assert d['grant']=={'W':row['W'],'C':row['C']} and d['pool']['input']==30
 assert d['selection']==['main','entry',1] and d['context']['descriptors']['profile']=='a3b-pair'
 assert d['program']==json.loads((HERE/f'PROGRAM-{arm}.json').read_text())
 vals={};visiting=set()
 def value(k):
  if k not in vals:
   assert k not in visiting;visiting.add(k);x=d['pool'][k]
   vals[k]=('nat',x) if type(x) is int else ('tuple',tuple(value(p) for p in x[1])) if x[0]=='tuple' else ('case',x[1],x[2],x[3],value(x[4]))
   visiting.remove(k)
  return vals[k]
 allvals=[value(k) for k in d['pool']];assert len(set(allvals))==len(allvals)
 # exact outside descriptor identity not checked
 return len(b),hashlib.sha256(b).hexdigest()

def main():
 print('RLIMIT_AS',resource.getrlimit(resource.RLIMIT_AS))
 data=json.loads((HERE/'RESULTS.json').read_text())
 assert len(data)==128;count=0
 for row in data:
  n=row['n'];arm=row['arm'];val,q=(armA if arm=='A' else armB)(n)
  counts=(countA if arm=='A' else countB)(n)
  assert val==row['value'] and q==(row['W'],row['C']),(arm,n,q,row['W'],row['C'])
  actual=tuple(row[k] for k in ('paid','let_lines','analysis_lines','record_lines'))
  assert counts==actual,(arm,n,counts,actual)
  count+=1
  if n==30:print('candidate start',arm,audit_start(arm,row),flush=True)
 print('all',count,'independent cost/paid/structure/line checks pass',flush=True)
 print('Franklin small distinct partition involution tests / exceptions',test_franklin(),flush=True)
if __name__=='__main__':main()
