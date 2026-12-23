"""Independent direct cost recurrence for frozen programs. No evaluator or generated AST imported."""
from pathlib import Path
import json
P=Path(__file__).parent
class Price:
 def __init__(self):self.w=self.c=0;self.rows={}
 def pay(self,q,c=0):self.w+=q;self.c+=c
 def reads(self,n=1):self.pay(n)
 def call(self,arity):self.pay(1+arity) # each simple literal/local arg, call
 def add(self,a,b):self.reads(2);self.bin('add',a,b);return a+b
 def sub(self,a,b):self.reads(2);self.bin('sub',a,b);return max(a-b,0)
 def cmp(self,a,b):self.reads(2);self.bin('compare',a,b);return (a>b)-(a<b)
 def bin(self,k,a,b):
  A,B=max(1,a.bit_length()),max(1,b.bit_length());m=max(A,B);p=(2*(A+B+2)).bit_length()
  if k=='add':self.pay(A+B+3*(m+1)+4*p,max(1,(a+b).bit_length()))
  elif k=='sub':self.pay(A+B+A+2*(m+1)+4*p,max(1,max(0,a-b).bit_length()))
  else:self.pay(A+B+4+4*p+(2*m if A==B else 0),2)
 def length(self,a):self.reads();self.pay(1+bl(len(a)),bl(len(a)));return len(a)
 def get(self,a,i):self.reads(2);self.pay(2+bl(i));return a[i]
 def tuple(self,*v):self.pay(sum(map(h,v))+len(v)+1,len(v)+1)
 def mul(self,a,b): # assumes args obtained and call charged before
  self.cmp(b,0)
  if b==0:self.reads();return 0
  self.reads() # a left operand
  self.reads() # a call arg
  z=self.sub(b,1);self.pay(1);r=self.mul(a,z);self.bin('add',a,r);return a+r
 def row(self,n,extras,cell,mode): # row entry: args/row call paid by caller; cell function includes call + reads
  r=[]
  if mode=='table':
   self.reads();self.pay(n+1,n+1)
   for i in range(n):self.pay(1+bl(i),bl(i));v=cell(i);self.pay(h(v));r.append(v)
   return tuple(r)
  self.call(2+extras+(mode=='append'))
  for i in range(n):
   self.cmp(i,n)
   if mode=='chain':
    v=cell(i);r.append(v);self.add(i,1);self.reads(1+extras);self.pay(1)
   else:
    self.add(i,1);self.reads(2) # n, acc
    v=cell(i);r.append(v);self.tuple(*r);self.reads(extras);self.pay(1)
  self.cmp(n,n);self.reads()
  if mode=='append':return tuple(r)
  t=()
  for v in reversed(r):self.tuple(v,t);t=(v,t)
  return t
def bl(v):return max(1,v.bit_length())
def h(v):return bl(v) if type(v)==int else 1
def predict(task,mode):
 p=Price();p.pay(1)
 if task=='squares':
  p.call(1)
  def cell(i):p.call(1);p.call(2);return p.mul(i,i)
  v=p.row(4,0,cell,mode)
 elif task=='matrix':
  A=((1,2,3),(4,5,6));B=((7,8),(9,10),(11,12));x=(A,B,2)
  p.get(x,0);p.get(x,1);p.get(x,2);p.length(A);p.reads(3);p.length(B);p.pay(1)
  def cell(i):
   p.call(5);p.reads();row=p.get(A,i);p.reads(2);p.pay(1)
   def mcell(j):
    p.call(4);p.call(5)
    def dot(t):
     p.cmp(t,3)
     if t==3:p.reads();return 0
     a=p.get(row,t);q=p.get(B,t);p.reads();p.pay(2+bl(j));b=q[j];p.pay(1);v=p.mul(a,b)
     p.add(t,1);p.reads(4);p.pay(1);r=dot(t+1);p.bin('add',v,r);return v+r
    return dot(0)
   return p.row(2,3,mcell,mode)
  v=p.row(2,4,cell,mode)
 elif task=='poly':
  A=(1,2,3);B=(4,5);x=(A,B)
  p.get(x,0);p.get(x,1);p.length(A);p.length(B);p.pay(1);p.cmp(len(A),len(B));p.reads();p.reads(2);p.pay(1)
  def coef(i,a):p.call(2);p.reads();p.length(a);p.bin('compare',i,len(a));return p.get(a,i) if i<len(a) else (p.reads() or 0)
  def cell(i):p.call(3);a=coef(i,A);b=coef(i,B);p.bin('add',a,b);return a+b
  v=p.row(3,2,cell,mode)
 elif task=='sieve':
  p.call(1)
  def rem(a,d):
   p.cmp(a,d)
   if a<d:p.reads();return a
   z=p.sub(a,d);p.reads();p.pay(1);return rem(z,d)
  def unmarked(i,d):
   p.cmp(d,i)
   if d>=i:p.reads();return 1
   p.call(2);r=rem(i,d);p.reads();p.bin('compare',r,0)
   if r==0:p.reads();return 0
   p.reads();z=p.add(d,1);p.pay(1);return unmarked(i,z)
  def cell(i):
   p.call(1);p.cmp(i,2)
   if i<2:p.reads();return 0
   p.call(2);return unmarked(i,2)
  v=p.row(10,0,cell,mode)
 elif task in ('reverse','sort'):
  A=(3,1,4,1);n=len(A);p.length(A);p.call(3)
  def reverse(i):
   p.call(3);p.reads();v=p.sub(n,1);p.reads();p.bin('sub',v,i);p.pay(2+bl(v-i));return A[v-i]
  def before(v,j,target,k):
   p.cmp(v,target)
   if v==target:p.cmp(j,k)
   p.reads();return int((v,j)<(target,k))
  def rank(j,k,target):
   p.cmp(j,n)
   if j==n:p.reads();return 0
   v=p.get(A,j);p.reads(3);p.pay(1);a=before(v,j,target,k)
   p.add(j,1);p.reads(4);p.pay(1);b=rank(j+1,k,target);p.bin('add',a,b);return a+b
  def find(k,r):
   p.cmp(k,n)
   if k==n:p.reads();return ()
   p.reads(4);v=p.get(A,k);p.pay(1);rank_=rank(0,k,v);p.reads();p.bin('compare',rank_,r)
   if rank_==r:
    v=p.get(A,k);p.reads();p.tuple(v,k);return v,k
   p.add(k,1);p.reads(3);p.pay(1);return find(k+1,r)
  def sort(i):p.call(3);p.call(4);return find(0,i)
  v=p.row(n,2,reverse if task=='reverse' else sort,mode)
 return p.w,p.c
if __name__=='__main__':
 with open(P/'PRICE-PREDICTIONS.jsonl','w') as f:
  for task in ('squares','matrix','poly','sieve','reverse','sort'):
   for mode in ('chain','append','table'):
    w,c=predict(task,mode);print(json.dumps({'task':task,'mode':mode,'paid':[w,c]}),file=f)
