"""Own executable value/price subset plus staged B/C comparison. Not canonical E3."""
from values import *
import sys,json
from collections import Counter
sys.setrecursionlimit(12000)
class Meter:
 def __init__(self,g,defs={},mode='bool',grant=(10**15,10**15),cap=500000,trace=False):
  self.g=g;self.defs=defs;self.mode=mode;self.grant=list(grant);self.left=list(grant);self.paid=[0,0];self.e=0;self.rows=Counter();self.buckets=Counter();self.cap=cap;self.trace=[] if trace else None;self.cmp=[];self.last=None;self.maxframe=0;self.pool={}
 def note(self,x):
  if self.trace is not None:self.trace.append(x)
 def pay(self,k,w,c,extra=None):
  if self.e>=self.cap:raise Limit('model event cap')
  q=[w,c];before=self.left[:];df=[max(0,x-y) for x,y in zip(q,before)];e={'event':k,'request':q,'deficits':df,'before':before}
  if extra is not None:e['detail']=extra
  self.last=e
  if any(df):e.update(debit=[0,0],after=before,paid=self.paid[:]);self.note(e);raise Cut('work' if df[0] else 'construction')
  self.e+=1;self.rows[k]+=1;self.buckets[k+'.W']+=w;self.buckets[k+'.C']+=c;self.paid[0]+=w;self.paid[1]+=c;self.left[0]-=w;self.left[1]-=c
  e.update(debit=q,after=self.left[:],paid=self.paid[:]);self.note(e)
 def compare(self,a,b):
  before=self.paid[:];e0=self.e;frames=[(a,b,(),None)]
  def rel(x,y):return (x>y)-(x<y)
  def meta(x,y,path,tag):
   self.pay('eq.meta',bits(x)+bits(y)+1,0,{'path':path,'component':tag});return rel(x,y)
  # stack entries active parent with next index. A new pair is observed once, then children visited ascending.
  stack=[('pair',a,b,(),0)]
  rank={'nat':0,'tuple':1,'case':2}
  sign=0;reason=None;diff=None
  while stack:
   self.maxframe=max(self.maxframe,len(stack));kind,x,y,path,i=stack.pop()
   if kind=='next':
    if i>=len(x.c):continue
    self.pay('eq.slot',2,0,{'path':path,'index':i});stack.append(('next',x,y,path,i+1));stack.append(('pair',x.c[i],y.c[i],path+(i,),0));continue
   self.pay('eq.header',2,0,{'path':path})
   if x.k!=y.k:sign=rel(rank[x.k],rank[y.k]);reason='kind'
   elif x.k=='nat':
    a0,b0=bits(x.n),bits(y.n);sign=meta(a0,b0,path,'width');reason='width'
    if not sign:
     self.pay('eq.scan',2*a0,0,{'path':path,'width':a0});sign=rel(x.n,y.n);reason='digits'
   elif x.k=='tuple':sign=meta(len(x.c),len(y.c),path,'arity');reason='arity'
   else:
    sign=meta(self.g.ranks[x.n[0]],self.g.ranks[y.n[0]],path,'choice');reason='choice'
    if not sign:sign=meta(x.n[1],y.n[1],path,'ordinal');reason='ordinal'
   if sign:diff=path;break
   if x.k!='nat' and x.c:stack.append(('next',x,y,path,0))
  walk=[self.paid[i]-before[i] for i in range(2)]
  if self.mode in ('bool','order'):
   self.pay('eq.result',3,2);out=self.g.case('truth' if self.mode=='bool' else 'order',int(sign==0) if self.mode=='bool' else sign+1,self.g.empty)
  elif sign:
   indices=[]
   for i in diff:self.pay('eq.index',1+bits(i),bits(i));indices.append(self.g.nat(i))
   j=len(indices);self.pay('eq.path',sum(map(h,indices))+j+1,j+1);p=self.g.tup(indices);self.pay('eq.witness',3,2);out=self.g.case('option',1,p)
  else:out=self.g.none
  r={'sign':sign,'path':list(diff) if diff is not None else None,'reason':reason if sign else None,'walk':walk,'paid':[self.paid[i]-before[i] for i in range(2)],'events':self.e-e0,'out':serial(out)}
  self.cmp.append(r);self.note({'comparison':r});return out
 def call(self,n,args):
  d=self.defs[n];return self.ev(d['body'],dict(zip(d['params'],args,strict=True)))
 def ev(self,e,b):
  k=e[0]
  if k=='var':self.pay('local',1,0);return b[e[1]]
  if k=='lit':
   self.pay('literal',1,0);key=json.dumps(e[1],sort_keys=True)
   if key not in self.pool:self.pool[key]=self.g.build(e[1]) if e[1]!=[] else self.g.empty
   return self.pool[key]
  if k=='let':v=self.ev(e[2],b);return self.ev(e[3],dict(b,**{e[1]:v}))
  if k=='call':
   args=[self.ev(x,b) for x in e[2:]];self.pay('call',1,0);return self.call(e[1],args)
  if k=='choose':
   x=self.ev(e[1],b)
   if x.k!='case' or x.n[0]!=e[2]:return self.g.none
   return self.ev(next((t for j,t in e[3] if j==x.n[1]),e[4]),b)
  if k=='equal':
   a=self.ev(e[1],b);z=self.ev(e[2],b);return self.compare(a,z)
  if k=='tuple':
   args=tuple(self.ev(x,b) for x in e[1:]);self.pay('tuple',sum(map(h,args))+len(args)+1,len(args)+1);return self.g.tup(args)
  if k=='case':
   x=self.ev(e[3],b);self.pay('case',h(x)+2,2);return self.g.case(e[1],e[2],x)
  if k=='length':
   x=self.ev(e[1],b)
   if x.k=='tuple':self.pay('length',1+bits(len(x.c)),bits(len(x.c)));return self.g.nat(len(x.c))
   self.pay('length.wrong',h(x)+1,0);return self.g.none
  if k=='get':
   x,i=[self.ev(t,b) for t in e[1:]]
   if x.k=='tuple' and i.k=='nat' and i.n<len(x.c):self.pay('get',2+bits(i.n),0);return x.c[i.n]
   self.pay('get.wrong',h(x)+h(i)+1,0);return self.g.none
  if k in ('add','sub','compare'):
   x,y=[self.ev(t,b) for t in e[1:]]
   if x.k!='nat' or y.k!='nat':self.pay(k+'.wrong',h(x)+h(y)+1,0);return self.g.none
   a,b0=x.n,y.n;A,B=bits(a),bits(b0);m=max(A,B);p=bits(2*(A+B+2))
   if k=='add':r=a+b0;self.pay(k,A+B+3*(m+1)+4*p,bits(r));return self.g.nat(r)
   if k=='sub':r=max(0,a-b0);self.pay(k,2*A+B+2*(m+1)+4*p,bits(r));return self.g.nat(r)
   self.pay(k,A+B+4+4*p+(2*m if A==B else 0),2);return self.g.case('order',(a>b0)-(a<b0)+1,self.g.empty)
  raise ValueError(e)
 def run(self,arg):
  try:self.pay('entry',1,0);return {'kind':'return','value':serial(self.call('main',[arg]))}
  except Cut as x:return {'kind':'stop','axis':x.args[0],'event':self.last}
  except (Limit,RecursionError) as e:return {'kind':'incomplete','reason':str(e)}
 def stats(self):return {'paid':self.paid,'events':self.e,'rows':dict(self.rows),'buckets':dict(self.buckets),'comparisons':self.cmp,'max_walk_stack':self.maxframe}
