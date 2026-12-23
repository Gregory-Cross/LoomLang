"""Extension model reuses exact bound 0392 value/tariff evaluator, overrides control and self-tail dispatch."""
from e3_model import *
@dataclass(frozen=True)
class Tail:
 args:tuple
class LoopMeter(Meter):
 def __init__(self,*a,**kw):
  super().__init__(*a,**kw);self.peak=0;self.loopid=0;self.turns={}
 def call(self,name,args):
  if 'rules' in self.defs[name]:
   self.peak=max(self.peak,len(self.stack)+1);return super().call(name,args)
  d=self.defs[name];self.active+=1;self.stack.append(self.active);self.peak=max(self.peak,len(self.stack));self.note({'kind':'activation','name':name,'id':self.active})
  try:
   while True:
    env=dict(zip(d['params'],args,strict=True));r=self.tail(d['body'],env,name)
    if not isinstance(r,Tail):return r
    args=r.args;old=self.stack[-1];self.active+=1;self.stack[-1]=self.active
    self.note({'kind':'activation-replaced-model','name':name,'previous':old,'id':self.active})
  finally:self.stack.pop()
 def choose_body(self,e,env):
  v=self.ev(e[1],env)
  if not isinstance(v,Case) or v.name!=e[2]:return None
  for j,t in e[3]:
   if j==v.j:return t
  return e[4]
 def tail(self,e,env,name):
  k=e[0]
  if k=='call' and e[1]==name:
   args=tuple(self.ev(x,env) for x in e[2:]);self.pay('call',1,0,{'target':name});return Tail(args)
  if k=='let':
   v=self.ev(e[2],env);return self.tail(e[3],dict(env,**{e[1]:v}),name)
  if k=='choose':
   t=self.choose_body(e,env);return self.tail(t,env,name) if t is not None else NONE
  return self.ev(e,env)
 def ev(self,e,env):
  k=e[0]
  if k=='caseLit':
   self.pay('literal',1,0);return Case(e[1],e[2],())
  if k=='for':
   _,i,s,ne,seed,body=e;n=self.ev(ne,env);v=self.ev(seed,env)
   if type(n)!=int:self.pay('for.wrong',h(n)+1,0);return NONE
   self.loopid+=1;lid=self.loopid;self.turns[lid]=0;self.note({'kind':'loop-enter','loop':lid,'n':n,'seed':serial(v)})
   try:
    for j in range(n):
     self.pay('for.turn',1+bits(j),bits(j),{'loop':lid,'index':j});self.turns[lid]+=1
     vv=self.ev(body,dict(env,**{i:j,s:v}))
     self.note({'kind':'carry-update','loop':lid,'index':j,'old':serial(v),'new':serial(vv)});v=vv
    self.note({'kind':'loop-return','loop':lid,'carry':serial(v)});return v
   except (Cut,Failure,Limit):
    self.note({'kind':'loop-abandon-model','loop':lid,'last_carry':serial(v)});raise
  if k=='while':
   _,s,seed,test,ch,j,body=e;v=self.ev(seed,env);self.loopid+=1;lid=self.loopid;self.turns[lid]=0;self.note({'kind':'loop-enter','loop':lid,'seed':serial(v)})
   try:
    while True:
     local=dict(env,**{s:v});p=self.ev(test,local)
     self.note({'kind':'while-test','loop':lid,'result':serial(p)})
     if not isinstance(p,Case) or p.name!=ch:return NONE
     if p.j!=j:
      self.note({'kind':'loop-return','loop':lid,'carry':serial(v)});return v
     self.pay('while.turn',1,0,{'loop':lid,'turn':self.turns[lid]});self.turns[lid]+=1
     vv=self.ev(body,local);self.note({'kind':'carry-update','loop':lid,'old':serial(v),'new':serial(vv)});v=vv
   except (Cut,Failure,Limit):
    self.note({'kind':'loop-abandon-model','loop':lid,'last_carry':serial(v)});raise
  return super().ev(e,env)
