"""Small expression trees compiled to explicit priced resolved graph sites."""
import copy
from model import start
def P(k,x,y):return ('prim',k,x,y)
def C(k,*xs):return ('call',k,*xs)
def L(x):return ('local',x)
def N(x):return ('nat',x)
def T(*xs):return ('tuple',*xs)
def G(x,i):return ('get',x,N(i))
def B(x,y,lo,eq,hi):return ('select',P('compare',x,y),lo,eq,hi)
def Let(x,a,b):return ('let',x,a,b)
def add(x,y):return P('add',x,y)
def sub(x,y):return P('sub',x,y)
def mul(x,y):return P('mul',x,y)
def div(x,y):return P('divmod',x,y)
def build(task,enabled,n,algebra=False):
 defs={};pool={}
 def fn(name,params,expr):
  sites={};i=0
  def rec(e,env):
   nonlocal i
   s='s'+str(i);i+=1;k,*a=e
   if k=='local':v=['local',env[a[0]]]
   elif k=='nat':
    label='n'+str(a[0]);pool[label]=a[0];v=['literal',label]
   elif k=='prim':v=['prim',a[0],[rec(x,env) for x in a[1:]]]
   elif k=='call':v=['call',a[0],[rec(x,env) for x in a[1:]]]
   elif k=='tuple':v=['tuple',[rec(x,env) for x in a]]
   elif k=='get':v=['get',rec(a[0],env),rec(a[1],env)]
   elif k=='let':v=['let',rec(a[1],env),rec(a[2],{**env,a[0]:name+'.'+s})]
   elif k=='select':v=['case_of',rec(a[0],env),'order',[[j,rec(x,env)] for j,x in enumerate(a[1:])],None]
   else:raise ValueError(k)
   sites[s]=v;return s
  root=rec(expr,{p:name+'.'+p for p in params});defs[name]={'parameters':params,'root':root,'sites':sites}
 x,y=L('x'),L('y')
 # Digit decomposition with divmod. Recursion returns high bits, then append low.
 for k in ('and','or','xor'):
  if k in enabled:expr=P(k,x,y)
  elif algebra and len(set(('and','or','xor'))-enabled)==1:
   expr=sub(add(x,y),P('or',x,y)) if k=='and' else sub(add(x,y),P('and',x,y)) if k=='or' else sub(P('or',x,y),P('and',x,y))
  else:
   a,b=L('a'),L('b');q,r=L('q'),L('r');ab=mul(G(q,1),G(r,1))
   low=ab if k=='and' else sub(add(G(q,1),G(r,1)),ab if k=='or' else add(ab,ab))
   tail=add(mul(N(2),C('b'+k,G(q,0),G(r,0))),low)
   expr=B(add(x,y),N(0),N(0),N(0),Let('q',div(x,N(2)),Let('r',div(y,N(2)),tail)))
  fn('b'+k,['x','y'],expr)
 for k in ('shl','shr'):
  expr=P(k,x,y) if k in enabled else B(y,N(0),x,x,C('b'+k,add(x,x) if k=='shl' else G(div(x,N(2)),0),sub(y,N(1))))
  fn('b'+k,['x','y'],expr)
 fn('pop',['x'],B(x,N(0),N(0),N(0),Let('q',div(x,N(2)),add(G(L('q'),1),C('pop',G(L('q'),0))))))
 fn('highest',['x'],B(x,N(2),N(0),add(N(1),C('highest',G(div(x,N(2)),0))),add(N(1),C('highest',G(div(x,N(2)),0)))))
 # separate input getters; main unary tuple of input numbers
 v=L('v');at=lambda i:G(v,i)
 if task==0:e=T(C('band',at(0),at(1)),C('bor',at(0),at(1)),C('bxor',at(0),at(1)))
 elif task==1:e=G(div(C('pop',C('band',at(0),at(1))),N(2)),1)
 elif task==2:
  # Repeated union of rows for every set bit; n rounds, enough for closure.
  def extend(mask,j):
   if j==n:return mask
   return Let('m'+str(j),mask,Let('new'+str(j),C('selectrow',L('m'+str(j)),at(j+1),N(1<<j)),extend(C('bor',L('m'+str(j)),L('new'+str(j))),j+1)))
  fn('selectrow',['m','r','b'],B(C('band',L('m'),L('b')),N(0),N(0),N(0),L('r')))
  # use same original graph rows, repeated scan in fixed number;
  # generated round helper takes mask+row tuple
  fn('round',['m','v'],extend(L('m'),0))
  e=at(0)
  for j in range(n):e=C('round',e,v)
 elif task==3:
  # Sieve fixed n: composite mask built by OR of multiples of each candidate
  # test candidate bit against accumulated composite mask before marking.
  fn('mark',['m','b','r'],B(C('band',L('m'),L('b')),N(0),L('m'),C('bor',L('m'),L('r')),L('m')))
  e=at(0)
  for j in range(2,n+1):
   mask=sum(1<<k for k in range(j*j,n+1,j))
   e=C('mark',e,N(1<<j),N(mask))
  e=C('band',C('bxor',e,N((1<<(n+1))-1)),N(((1<<(n+1))-1)^3))
 elif task==4:
  # pack two n-bit fields, recover both from packed word; no hidden extraction.
  e=Let('z',C('bor',at(0),C('bshl',at(1),N(n))),T(C('band',L('z'),N((1<<n)-1)),C('bshr',L('z'),N(n))))
 else:e=Let('z',C('bshl',at(0),at(1)),T(L('z'),C('bshr',L('z'),at(1)),C('highest',at(0))))
 fn('main',['v'],e)
 # drop unreachable helpers
 todo=['main'];keep=set()
 while todo:
  d=todo.pop()
  if d in keep:continue
  keep.add(d);todo.extend(a[1] for a in defs[d]['sites'].values() if a[0]=='call')
 return {'program':{'entry':'main','definitions':{k:v for k,v in defs.items() if k in keep}},'pool':pool,'declarations':[],'builtin_pool':[]}
