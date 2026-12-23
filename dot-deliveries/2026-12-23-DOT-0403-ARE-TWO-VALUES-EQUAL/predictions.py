"""Independent recursive content/cost recurrence; no actual model, graph or source generator imported."""
import json
from pathlib import Path
P=Path(__file__).parent
def bits(n):return max(1,n.bit_length())
def h(x):return bits(x) if type(x)==int else 1
def rel(a,b):return (a>b)-(a<b)
def kind(x):return 0 if type(x)==int else 1 if type(x)==list else 2
ranks={k:i for i,k in enumerate(sorted(['option','order','truth','key'],key=lambda k:(len(k.encode()),k.encode())))}
class PC:
 def __init__(self,mode):self.mode=mode;self.W=0;self.C=0;self.E=0;self.comparisons=[]
 def p(self,w,c=0):self.W+=w;self.C+=c;self.E+=1
 def reads(self,n=1):
  for i in range(n):self.p(1)
 def m(self,a,b):self.p(bits(a)+bits(b)+1);return rel(a,b)
 def walk(self,x,y,path=()):
  self.p(2)
  k,l=kind(x),kind(y)
  if k!=l:return rel(k,l),path,'kind'
  if k==0:
   a,b=bits(x),bits(y);q=self.m(a,b)
   if q:return q,path,'width'
   self.p(2*a);q=rel(x,y);return (q,path,'digits') if q else (0,None,None)
  if k==1:
   q=self.m(len(x),len(y))
   if q:return q,path,'arity'
   children=zip(x,y)
  else:
   a,b=x['case'],y['case'];q=self.m(ranks[a[0]],ranks[b[0]])
   if q:return q,path,'choice'
   q=self.m(a[1],b[1])
   if q:return q,path,'ordinal'
   children=[(a[2],b[2])]
  for i,(a,b) in enumerate(children):
   self.p(2);q,p,r=self.walk(a,b,path+(i,))
   if q:return q,p,r
  return 0,None,None
 def equal(self,x,y):
  w,c,e=self.W,self.C,self.E;q,p,r=self.walk(x,y);walk=self.W-w
  if self.mode=='bool':self.p(3,2);out={'case':['truth',int(q==0),[]]}
  elif q:
   j=len(p);s=sum(bits(i) for i in p)
   for i in p:self.p(1+bits(i),bits(i))
   self.p(s+j+1,j+1);self.p(3,2);out={'case':['option',1,list(p)]}
  else:out={'case':['option',0,[]]}
  self.comparisons.append(dict(sign=q,path=list(p) if p is not None else None,reason=r,walk=[walk,0],paid=[self.W-w,self.C-c],events=self.E-e,out=out));return int(q==0)
 def eqtest(self,a,b):self.reads(2);r=self.equal(a,b);self.reads();return r
 def get(self,a,i):self.reads(2);self.p(2+bits(i));return a[i]
 def length(self,a):self.reads();j=len(a);self.p(1+bits(j),bits(j));return j
 def prim(self,k,a,b):
  A,B=bits(a),bits(b);m=max(A,B);p=bits(2*(A+B+2))
  if k=='compare':self.p(A+B+4+4*p+(2*m if A==B else 0),2);return rel(a,b)
  if k=='add':v=a+b;self.p(A+B+3*(m+1)+4*p,bits(v));return v
  v=max(0,a-b);self.p(2*A+B+2*(m+1)+4*p,bits(v));return v
 def add(self,a,b):self.reads(2);return self.prim('add',a,b)
 def cmp(self,a,b):self.reads(2);return self.prim('compare',a,b)
 def tup(self,*a):self.p(sum(map(h,a))+len(a)+1,len(a)+1);return list(a)
 def seen(self,A,i,j):
  if self.cmp(j,i)>=0:self.reads();return 0
  a=self.get(A,j);b=self.get(A,i);self.p(1);r=self.eqtest(a,b);self.reads();q=self.prim('compare',r,1)
  if q==0:self.reads();return 1
  self.reads(2);t=self.add(j,1);self.p(1);return self.seen(A,i,t)
 def unique(self,A,i,n):
  if self.cmp(i,n)>=0:self.reads();return []
  self.reads(3);self.p(1);v=self.seen(A,i,0);self.reads();q=self.prim('compare',v,1)
  if q:
   a=self.get(A,i)
  self.reads();j=self.add(i,1);self.reads();self.p(1);tail=self.unique(A,j,n)
  return self.tup(a,tail) if q else tail
 def find(self,E,q,i):
  self.reads();n=self.length(E);z=self.prim('compare',i,n)
  if z>=0:self.reads();return {'case':['option',0,[]]}
  r=self.get(E,i);a=self.get(r,0);self.reads();self.p(1);v=self.eqtest(a,q);self.reads();z=self.prim('compare',v,1)
  if z==0:
   a=self.get(r,1);self.p(h(a)+2,2);return {'case':['option',1,a]}
  self.reads(2);j=self.add(i,1);self.p(1);return self.find(E,q,j)
def inputs(t):
 if t=='lists':return [[1,2,3,5],[1,2,3,5]]
 if t=='matrices':return [[[1,2],[3,4]],[[1,2],[3,4]]]
 if t=='trees':
  def f(d):return 7 if not d else [f(d-1),f(d-1)]
  return [f(6),f(6)]
 if t=='set':return [[1,2],[2,1],[1,2],[3,0]]
 if t=='lookup':
  def key(x):return {'case':['key',1,x]}
  return [[[key([1,2]),8],[key([2,1]),9],[key([2,1]),10]],key([2,1])]
 return [5,2,[7,4]]
def pred(t,m):
 A=inputs(t);p=PC(m);p.p(1)
 if t in ('lists','matrices','trees'):
  a=p.get(A,0);b=p.get(A,1);p.p(1);v=p.eqtest(a,b)
 elif t=='set':
  p.reads(2);n=p.length(A);p.p(1);v=p.unique(A,0,n)
 elif t=='lookup':
  a=p.get(A,0);b=p.get(A,1);p.reads();p.p(1);v=p.find(a,b,0)
 else:
  a=p.get(A,0);b=p.get(A,1);x=p.prim('add',a,b);a=p.get(A,0);b=p.get(A,1);y=p.prim('sub',a,b);a=p.tup(x,y);b=p.get(A,2);p.p(1);v=p.eqtest(a,b)
 return dict(task=t,mode=m,value=v,paid=[p.W,p.C],events=p.E,comparisons=p.comparisons)
if __name__=='__main__':
 with open(P/'PRICE-PREDICTIONS.jsonl','w') as o:
  for t in ('lists','matrices','trees','set','lookup','checker'):
   for m in ('bool','evidence'):print(json.dumps(pred(t,m),separators=(',',':')),file=o)
