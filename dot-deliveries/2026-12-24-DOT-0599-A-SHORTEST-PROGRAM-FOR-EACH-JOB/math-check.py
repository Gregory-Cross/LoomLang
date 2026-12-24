"""Exact untariffed DSL interpreter for healthy finite workloads.
Not reference semantics. Check mathematical output, not bills."""
from jobs import program,case,grid,render
def evaluate(defs,x):
 def invoke(fn,args):
  while True:
   ps,e=defs[fn];r=ev(e,dict(zip(ps,args)),True)
   if type(r)==tuple and len(r)==3 and r[0]=='tail':fn,args=r[1:];continue
   return r
 def ev(e,env,tail=False):
  op=e[0]
  if op=='local':return env[e[1]]
  if op=='num':return e[1]
  if op=='let':return ev(e[3],env|{e[1]:ev(e[2],env)},tail)
  if op=='call':
   a=[ev(v,env) for v in e[2]]
   return ('tail',e[1],a) if tail else invoke(e[1],a)
  if op=='tuple':return [ev(v,env) for v in e[1]]
  if op=='get':return ev(e[1],env)[ev(e[2],env)]
  if op=='length':return len(ev(e[1],env))
  if op=='comparechoose':
   a,b=ev(e[1],env),ev(e[2],env)
   return ev(e[3 if a<b else 4 if a==b else 5],env,tail)
  if op=='prim':
   a,b=ev(e[2],env),ev(e[3],env);kind=e[1]
   return {'add':lambda:a+b,'sub':lambda:max(0,a-b),'mul':lambda:a*b,'divmod':lambda:list(divmod(a,b)),'shr':lambda:a>>b,'shl':lambda:a<<b,'and':lambda:a&b,'or':lambda:a|b,'xor':lambda:a^b}[kind]()
  raise ValueError(e)
 return invoke('main',[x])
if __name__=='__main__':
 count=0
 for job,n,arm,control in grid():
  e4=arm=='B4';v,w=case(job,n,e4,control);got=render(evaluate(program(job,e4),v))
  assert got==w,(job,n,arm,control);count+=1
 print(f'{count} mathematical source outputs agree with separate exact Python formula; no tariff inference.')
