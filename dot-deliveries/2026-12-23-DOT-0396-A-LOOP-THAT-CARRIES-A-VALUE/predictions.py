"""Independent direct recurrence over mathematical carries. No evaluator/program imports."""
import json
from pathlib import Path
P=Path(__file__).parent
def bits(n):return max(1,n.bit_length())
def h(v):return bits(v) if type(v)==int else 1
class PCost:
 def __init__(self,mode):self.w=self.c=0;self.mode=mode;self.events=0;self.steps=[]
 def pay(self,w,c=0):self.w+=w;self.c+=c;self.events+=1
 def read(self,n=1):
  for _ in range(n):self.pay(1)
 def bin(self,k,a,b):
  A,B=bits(a),bits(b);m=max(A,B);p=bits(2*(A+B+2))
  if k=='add':self.pay(A+B+3*(m+1)+4*p,bits(a+b));return a+b
  if k=='sub':self.pay(2*A+B+2*(m+1)+4*p,bits(max(a-b,0)));return max(a-b,0)
  self.pay(A+B+4+4*p+(2*m if A==B else 0),2);return (a>b)-(a<b)
 def add(self,a,b):self.read(2);return self.bin('add',a,b)
 def sub(self,a,b):self.read(2);return self.bin('sub',a,b)
 def cmp(self,a,b):self.read(2);return self.bin('compare',a,b)
 def got(self,a,i):self.read();self.pay(2+bits(i));return a[i] # existing tuple value then literal index
 def get(self,a,i):self.read();return self.got(a,i)
 def lent(self,a):self.pay(1+bits(len(a)),bits(len(a)));return len(a)
 def tuple(self,*a):self.pay(sum(map(h,a))+len(a)+1,len(a)+1);return a
 def mul(self,a,b):
  self.cmp(b,0)
  if b==0:self.read();return 0
  self.read(2);z=self.sub(b,1);self.pay(1);r=self.mul(a,z);return self.bin('add',a,r)
 def rem(self,a,b):
  self.cmp(a,b)
  if a<b:self.read();return a
  z=self.sub(a,b);self.read();self.pay(1);return self.rem(z,b)
 def test(self,t,s): # helper call args already obtained
  if t!='search':
   r=self.get(s,1 if t=='euclid' else 0);self.read();return self.bin('compare',r,0)>0
  i=self.get(s,0);a=self.get(s,1);n=self.lent(a);q=self.bin('compare',i,n)
  if q>=0:self.read();return False
  a=self.get(s,1);i=self.get(s,0);self.pay(2+bits(i));v=a[i];target=self.get(s,2);q=self.bin('compare',v,target);self.read();return q!=0
 def step(self,t,s):
  if t=='sum':
   r=self.get(s,0);self.read();a=self.bin('sub',r,1)
   x=self.get(s,1);y=self.get(s,0);b=self.bin('add',x,y)
   return self.tuple(a,b)
  if t=='power':
   r=self.get(s,0);self.read();a=self.bin('sub',r,1)
   v=self.get(s,1);b=self.get(s,2);self.pay(1);c=self.mul(v,b);q=self.get(s,2);return self.tuple(a,c,q)
  if t=='euclid':
   b=self.get(s,1);a=self.get(s,0);z=self.get(s,1);self.pay(1);c=self.rem(a,z);return self.tuple(b,c)
  if t=='search':
   i=self.get(s,0);self.read();a=self.bin('add',i,1);b=self.get(s,1);c=self.get(s,2);return self.tuple(a,b,c)
  if t=='fib':
   r=self.get(s,0);self.read();a=self.bin('sub',r,1);b=self.get(s,2);q=self.get(s,1);z=self.get(s,2);c=self.bin('add',q,z);return self.tuple(a,b,c)
  if t=='inner':
   r=self.get(s,0);self.read();a=self.bin('sub',r,1);q=self.get(s,1);self.read();b=self.bin('add',q,1);return self.tuple(a,b)
  if t=='nested':
   r=self.get(s,0);self.read();a=self.bin('sub',r,1)
   m=self.get(s,2);acc=self.get(s,1);ss=self.tuple(m,acc);bound=self.get(s,2);self.pay(1)
   z=self.drive('inner',ss,bound);b=self.got(z,1);c=self.get(s,2);return self.tuple(a,b,c)
  raise ValueError(t)
 def drive(self,t,s,bound):
  mode=self.mode;exact=t not in ('euclid','search')
  if mode=='count':
   self.read(2)
   for i in range(bound):
    self.pay(1+bits(i),bits(i))
    if not exact:
     self.read(2)
     if not self.test(t,s):self.read();self.steps.append((t,'stutter'));continue
    self.read(2);s=self.step(t,s);self.steps.append((t,'step'))
   return s
  if mode=='while':self.read()
  while True:
   self.read(2)
   if not self.test(t,s):
    if mode=='self':self.read()
    return s
   if mode=='while':self.pay(1)
   self.read(2);s=self.step(t,s);self.steps.append((t,'step'))
   if mode=='self':self.read(2) # read limit, self call
def predict(t,mode):
 p=PCost(mode);p.pay(1)
 if t=='sum':
  p.read(2);s=p.tuple(4,0);p.read();bound=4;out=1
 elif t=='power':
  x=(2,4);a=p.get(x,1);p.read();b=p.get(x,0);s=p.tuple(a,1,b);bound=p.get(x,1);out=1
 elif t=='euclid':
  x=(6,4);a=p.get(x,0);b=p.get(x,1);s=p.tuple(a,b);bound=p.get(x,1);out=0
 elif t=='search':
  x=((8,3,7,3,9),7);p.read();a=p.get(x,0);b=p.get(x,1);s=p.tuple(0,a,b);bound=p.lent(p.get(x,0));out=0
 elif t=='fib':
  p.read(3);s=p.tuple(5,0,1);p.read();bound=5;out=None
 elif t=='nested':
  x=(2,3);a=p.get(x,0);p.read();b=p.get(x,1);s=p.tuple(a,0,b);bound=p.get(x,0);out=1
 else:raise ValueError(t)
 p.read(3);z=p.drive(t,s,bound)
 if out is None:
  a=p.get(z,1);b=p.get(z,2);v=p.tuple(a,b)
 else:v=p.got(z,out)
 return {'task':t,'mode':mode,'value':v,'paid':[p.w,p.c],'events':p.events,'steps':p.steps}
if __name__=='__main__':
 with open(P/'PRICE-PREDICTIONS.jsonl','w') as f:
  for t in ('sum','power','euclid','search','fib','nested'):
   for m in ('self','count','while'):print(json.dumps(predict(t,m),separators=(',',':')),file=f)
