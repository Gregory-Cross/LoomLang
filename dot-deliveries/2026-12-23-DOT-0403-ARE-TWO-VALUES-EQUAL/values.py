"""Finite immutable graph of obtained values. Allocation identity is not semantic price."""
from dataclasses import dataclass
@dataclass(eq=False,frozen=True)
class V:
 k:str
 n:object
 c:tuple
 uid:int
class Graph:
 def __init__(self,decl=None):
  self.count=0;self.bind={};self.decl={'option':2,'order':3,'truth':2,**(decl or {})};self.ranks={k:i for i,k in enumerate(sorted(self.decl,key=lambda k:(len(k.encode()),k.encode(),self.decl[k])))}
  self.empty=self.tup(());self.none=self.case('option',0,self.empty)
 def node(self,k,n,c=()):
  self.count+=1
  if self.count>50000:raise Limit('physical node model ceiling')
  return V(k,n,tuple(c),self.count)
 def nat(self,x):assert type(x)==int and x>=0;return self.node('nat',x)
 def tup(self,a):return self.node('tuple',None,a)
 def case(self,k,j,v):assert k in self.decl and 0<=j<self.decl[k];return self.node('case',(k,j),(v,))
 def build(self,x):
  if type(x)==int:return self.nat(x)
  if type(x)==list:return self.tup(self.build(t) for t in x)
  if 'ref'in x:return self.bind[x['ref']]
  if 'bind'in x:
   name,t=x['bind'];assert name not in self.bind;v=self.build(t);self.bind[name]=v;return v
  if 'case'in x:
   k,j,t=x['case'];return self.case(k,j,self.build(t))
  raise ValueError(x)
 def shared(self,d,leaf=7):
  v=self.nat(leaf)
  for i in range(d):v=self.tup((v,v))
  return v
 def copied(self,d,leaf=7):
  if d==0:return self.nat(leaf)
  return self.tup((self.copied(d-1,leaf),self.copied(d-1,leaf)))
def bits(x):return max(1,x.bit_length())
def h(v):return bits(v.n) if v.k=='nat' else 1
def serial(v):
 if v.k=='nat':return v.n
 if v.k=='tuple':return [serial(x) for x in v.c]
 return {'case':[v.n[0],v.n[1],serial(v.c[0])]}
def metric(v):
 # exact DP only by physical identity for off-model diagnostic; no hidden effect on prices.
 memo={};todo=[(v,False)]
 while todo:
  x,done=todo.pop()
  if x.uid in memo:continue
  if not done:
   todo.append((x,True));todo.extend((t,False) for t in x.c if t.uid not in memo)
  else:
   children=[memo[t.uid] for t in x.c];memo[x.uid]=(1+sum(t[0] for t in children), (bits(x.n) if x.k=='nat' else 0)+sum(t[1] for t in children),1+max((t[2] for t in children),default=0))
 return {'T':memo[v.uid][0],'B':memo[v.uid][1],'height':memo[v.uid][2],'physical':len(memo)}
class Limit(Exception):pass
class Cut(Exception):pass
class Failure(Exception):pass
