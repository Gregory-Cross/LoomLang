"""Small executable E3-style value/price model plus PROPOSED table and append. Not canonical reference records."""
from dataclasses import dataclass
from collections import Counter
import hashlib,json,sys
sys.setrecursionlimit(10000)
@dataclass(frozen=True)
class Case:
 name:str
 j:int
 payload:object
NONE=Case('option',0,())
def bits(n):return max(1,n.bit_length())
def h(v):return bits(v) if type(v)==int else 1
def serial(v):
 if isinstance(v,Case):return ['case',v.name,v.j,serial(v.payload)]
 if type(v)==tuple:return ['tuple',*[serial(x) for x in v]]
 return v
def pack(x):
 if type(x)==int:return x
 if type(x)==list:return tuple(map(pack,x))
 raise ValueError(x)
class Cut(Exception):
 def __init__(self,axis,event):self.axis=axis;self.event=event
class Failure(Exception):
 def __init__(self,d,args):self.d=d;self.args_=args
class Limit(Exception):pass
class Meter:
 def __init__(self,defs,grant=(10**12,10**12),cap=100000,maxrow=10000,trace=False):
  self.defs=defs;self.initial=tuple(grant);self.left=list(grant);self.paid=[0,0];self.events=0;self.cap=cap;self.maxrow=maxrow;self.buckets=Counter();self.rows=Counter();self.trace=[] if trace else None;self.stack=[];self.builders=[];self.builder_count=0;self.active=0;self.maxlive=0;self.last=None
 def note(self,row):
  if self.trace is not None:self.trace.append(row)
 def pay(self,k,w,c,meta=None,possible=None):
  if self.events>=self.cap:raise Limit('event ceiling')
  before=self.left[:];d=[max(0,w-before[0]),max(0,c-before[1]) if c is not None else 0]
  if before[0]<w and possible is not None:
   lo,hi=(possible[0],possible[-1]) if isinstance(possible,range) else (min(possible),max(possible));dlo,dhi=max(0,lo-before[1]),max(0,hi-before[1]);c0=lo if lo==hi else None
   q=[w,c0];df=[d[0],dlo if dlo==dhi else None]
  else:q=[w,c];df=d
  row={'kind':'event','event':k,'activation':self.stack[-1] if self.stack else 0,'request':q,'before':before,'deficits':df}
  if meta is not None:row['meta']=meta
  self.last=row
  if any(d):
   row.update(debit=[0,0],after=before,paid=self.paid[:]);self.note(row)
   raise Cut('work' if d[0] else 'construction',row)
  self.left[0]-=w;self.left[1]-=c;self.paid[0]+=w;self.paid[1]+=c;self.events+=1;self.rows[k]+=1;self.buckets[k+'.W']+=w;self.buckets[k+'.C']+=c
  row.update(debit=[w,c],after=self.left[:],paid=self.paid[:]);self.note(row)
  return row
 def call(self,name,args):
  d=self.defs[name];self.active+=1;a=self.active;self.stack.append(a);self.note({'kind':'activation','name':name,'id':a})
  try:
   if 'rules' in d:
    for j,r in enumerate(d['rules']):
     env={}
     def match(p,v):
      if p[0]=='var':env[p[1]]=v;return True
      return isinstance(v,Case) and v.name==p[1] and v.j==p[2] and (match(p[3][0],v.payload) if p[3] else v.payload==())
     if all(match(p,v) for p,v in zip(r['patterns'],args)):
      self.note({'kind':'select-rule','rule':j,'activation':a});return self.ev(r['body'],env)
    raise Failure(name,args)
   return self.ev(d['body'],dict(zip(d['params'],args,strict=True)))
  finally:self.stack.pop()
 def ev(self,e,env):
  k=e[0]
  if k=='lit':self.pay('literal',1,0);return pack(e[1])
  if k=='var':self.pay('local',1,0);return env[e[1]]
  if k=='let':
   v=self.ev(e[2],env);return self.ev(e[3],dict(env,**{e[1]:v}))
  if k=='call':
   vals=[self.ev(x,env) for x in e[2:]];self.pay('call',1,0,{'target':e[1]});return self.call(e[1],vals)
  if k=='choose':
   v=self.ev(e[1],env)
   if not isinstance(v,Case) or v.name!=e[2]:return NONE
   for j,branch in e[3]:
    if j==v.j:return self.ev(branch,env)
   return self.ev(e[4],env) if e[4] is not None else NONE
  if k=='tuple':
   vals=tuple(self.ev(x,env) for x in e[1:]);self.pay('tuple',sum(map(h,vals))+len(vals)+1,len(vals)+1);return vals
  if k=='case':
   v=self.ev(e[3],env);self.pay('case',h(v)+2,2);return Case(e[1],e[2],v)
  if k=='length':
   a=self.ev(e[1],env)
   if type(a)==tuple:self.pay('length',1+bits(len(a)),bits(len(a)));return len(a)
   self.pay('length.wrong',h(a)+1,0);return NONE
  if k=='get':
   a=self.ev(e[1],env);i=self.ev(e[2],env)
   if type(a)==tuple and type(i)==int and i<len(a):self.pay('get',2+bits(i),0);return a[i]
   self.pay('get.wrong',h(a)+h(i)+1,0);return NONE
  if k in ('add','sub','compare'):
   a=self.ev(e[1],env);b=self.ev(e[2],env)
   if type(a)!=int or type(b)!=int:self.pay(k+'.wrong',h(a)+h(b)+1,0);return NONE
   A,B=bits(a),bits(b);m=max(A,B);p=bits(2*(A+B+2))
   if k=='compare':self.pay(k,A+B+4+4*p+(2*m if A==B else 0),2);return Case('order',0 if a<b else 1 if a==b else 2,())
   if k=='add':
    w=A+B+3*(m+1)+4*p;poss={A+1} if A==B and A>=2 else {m,m+1}
   else:
    w=2*A+B+2*(m+1)+4*p
    poss={1} if A<B else range(1,max(1,A-1)+1) if A==B else range(1,A+1) if A==B+1 else {A-1,A}
   if self.left[0]<w:self.pay(k,w,None,possible=poss)
   v=a+b if k=='add' else max(0,a-b)
   self.pay(k,w,bits(v));return v
  if k=='append':
   a=self.ev(e[1],env);v=self.ev(e[2],env)
   if type(a)!=tuple:self.pay('append.wrong',h(a)+h(v)+1,0);return NONE
   j=len(a)+1
   self.pay('append',sum(map(h,a))+h(v)+j+1,j+1)
   if j>self.maxrow:raise Limit('row model ceiling')
   return a+(v,)
  if k=='table':
   n=self.ev(e[2],env)
   if type(n)!=int:self.pay('table.wrong',h(n)+1,0);return NONE
   # Exact quote before allocation, do not materialize positions for huge n.
   bid=self.builder_count+1
   self.pay('table.reserve',n+1,n+1,{'builder':bid,'n':n})
   self.builder_count=bid
   if n>self.maxrow:raise Limit('row model ceiling after reserve')
   self.builders.append((bid,n));row=[];self.maxlive=max(self.maxlive,sum(n for _,n in self.builders))
   try:
    for i in range(n):
     self.pay('table.index',1+bits(i),bits(i),{'builder':bid,'i':i})
     v=self.ev(e[3],dict(env,**{e[1]:i}))
     self.pay('table.fill',h(v),0,{'builder':bid,'i':i,'value':serial(v)})
     row.append(v)
    self.note({'kind':'table.finalize','builder':bid,'n':n,'ordered':serial(tuple(row))});return tuple(row)
   except (Failure,Cut,Limit):
    self.note({'kind':'table.abandon','builder':bid,'filled':len(row),'n':n});raise
   finally:self.builders.pop()
  raise ValueError(e)
 def run(self,arg):
  try:
   self.pay('entry',1,0);v=self.call('main',[arg]);return {'kind':'return','result':serial(v)}
  except Cut as x:return {'kind':'stop','axis':x.axis,'event':x.event}
  except Failure as x:return {'kind':'failure','definition':x.d,'args':serial(tuple(x.args_))}
  except (Limit,RecursionError) as x:return {'kind':'incomplete','reason':str(x)}
 def report(self):return {'paid':self.paid,'left':self.left,'events':self.events,'rows':dict(self.rows),'price_buckets':dict(self.buckets),'max_private_row_slots':self.maxlive,'builder_count':self.builder_count}
