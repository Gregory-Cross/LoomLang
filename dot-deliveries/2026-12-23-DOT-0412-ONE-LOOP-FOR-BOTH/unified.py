"""Proposed unified counted model. Existing E3 arithmetic and frame model from bound prior 0396."""
from loops import *
class Unified(LoopMeter):
 def run(self,arg):
  def valid(e):
   if type(e)==dict:return all(valid(v) for v in e.values())
   if type(e)!=list:return True
   if e and e[0]=='unified':
    if len(e)!=6 or e[1] not in ('last','row') or e[2] not in ('I','U') or (e[1]=='last' and e[4] is None):return False
   return all(valid(a) for a in e)
  if not valid(self.defs):return {'kind':'pre-entry','cause':'unified-invalid-mix'}
  return super().run(arg)
 def ev(self,e,env):
  if e[0]!='unified':return super().ev(e,env)
  _,mode,schedule,ne,seed,body=e
  n=self.ev(ne,env);v=self.ev(seed,env) if seed is not None else None
  if mode=='last' and seed is None:raise ValueError('last without seed')
  if type(n)!=int:return NONE
  self.loopid+=1;lid=self.loopid;self.turns[lid]=0;row=[]
  self.note({'kind':'loop-enter','loop':lid,'bound_kind':'natural','mode':mode,'schedule':schedule})
  try:
   if mode=='row':
    if schedule=='U':
     self.pay('count.read',bits(n)+1,0,{'loop':lid,'count':n})
     self.pay('row.reserve',n+1,n+1,{'loop':lid,'count':n})
     if n>self.maxrow:raise Limit('reserve ceiling')
    else:self.pay('row.header',1,1,{'loop':lid})
   for i in range(n):
    self.pay('for.turn',1+bits(i),bits(i),{'loop':lid,'index':i});self.turns[lid]+=1
    x=self.ev(body,dict(env,**{'i':i,**({'carry':v} if seed is not None else {})}))
    if mode=='row':
     self.pay('row.fill' if schedule=='U' else 'row.append',h(x)+(schedule=='I'),int(schedule=='I'),{'loop':lid,'index':i,'value':serial(x)})
     if len(row)>=self.maxrow:raise Limit('row ceiling')
     row.append(x)
    if seed is not None:v=x
    self.note({'kind':'turn-publish-private','loop':lid,'index':i,'filled':len(row)})
   result=tuple(row) if mode=='row' else v
   self.note({'kind':'loop-finalize','loop':lid,'result':serial(result)});return result
  except (Cut,Failure,Limit):
   self.note({'kind':'loop-abandon','loop':lid,'filled':len(row),'publish':False});raise
