"""Emit exact resolved source for natural sieve and honest trial division."""
import json,sys
from pathlib import Path
def L(x):return ('local',x)
def N(x):return ('literal',('zero','one','two','three')[x] if type(x) is int else x)
def P(op,a,b):return ('prim',op,a,b)
def C(fn,*args):return ('call',fn,*args)
def G(a,i):return ('get',a,i)
def I(c,a,b):return ('if',c,a,b)
def Let(x,a,b):return ('let',x,a,b)
def eq(a,b):return C('eq',a,b)
def lt(a,b):return C('lt',a,b)
def add(a,b):return P('add',a,b)
def sub(a,b):return P('sub',a,b)
def shl(a,b):return P('shl',a,b)
def shr(a,b):return P('shr',a,b)
def band(a,b):return P('and',a,b)
def bor(a,b):return P('or',a,b)
def bxor(a,b):return P('xor',a,b)
def mul(a,b):return P('mul',a,b)

def make(defs,name,params,tree):
 sites={}
 def emit(x,env):
  t='s'+str(len(sites));sites[t]=None
  def f(a):return emit(a,env)
  op=x[0]
  if op=='local':r=['local',name+'.'+env[x[1]]]
  elif op=='literal':r=['literal',x[1]]
  elif op=='prim':r=['prim',x[1],[f(x[2]),f(x[3])]]
  elif op=='call':r=['call',x[1],[f(y) for y in x[2:]]]
  elif op=='get':r=['get',f(x[1]),f(x[2])]
  elif op=='if':r=['case_of',f(P('compare',x[1],N(1))),'order',[[1,f(x[2])]],f(x[3])]
  elif op=='let':r=['let',f(x[2]),emit(x[3],dict(env,**{x[1]:t}))]
  else:raise ValueError(op)
  sites[t]=r;return t
 root=emit(tree,{p:p for p in params});defs[name]={'parameters':params,'root':root,'sites':sites}
def common():
 d={}
 for name,j in [('eqResult',1),('ltResult',0)]:
  d[name]={'parameters':['x'],'rules':[{'patterns':[['con','order',j,[]]],'body':'yes'},{'patterns':[['var','z']],'body':'no'}],'sites':{'yes':['literal','one'],'no':['literal','zero']}}
 a,b=map(L,('a','b'))
 make(d,'eq',['a','b'],C('eqResult',P('compare',a,b)))
 make(d,'lt',['a','b'],C('ltResult',P('compare',a,b)))
 return d
def packed():
 d=common()
 v,span,n,p,alive,alln,h,m=map(L,('v','span','n','p','alive','all','h','m'))
 make(d,'repeat',['v','span','n'],I(lt(span,n),C('repeat',bor(v,shl(v,span)),add(span,span),n),v))
 make(d,'strike',['p','n','all'],band(shl(C('repeat',N(1),p,n),add(p,p)),alln))
 make(d,'sieve',['p','n','all','alive'],I(lt(mul(p,p),n),C('sieve',add(p,N(1)),n,alln,band(alive,bxor(alln,C('strike',p,n,alln)))),alive))
 make(d,'fold',['alive','h','n'],I(lt(h,n),Let('m',C('repeat',sub(shl(N(1),h),N(1)),add(h,h),n),C('fold',add(band(alive,m),band(shr(alive,h),m)),add(h,h),n)),alive))
 make(d,'pack',['n'],I(lt(n,N(2)),N(0),Let('all',sub(shl(N(1),n),N(1)),C('fold',C('sieve',N(2),n,alln,sub(alln,N(3))),N(1),n))))
 make(d,'check',['n'],I(eq(n,n),C('pack',n),N('false')))
 return d
def trial():
 d=common();p,k,n,c=map(L,('p','k','n','c'))
 make(d,'prime',['k','p'],I(lt(k,mul(p,p)),N(1),I(eq(G(P('divmod',k,p),N(1)),N(0)),N(0),C('prime',k,add(p,N(1))))))
 make(d,'count',['n','k','c'],I(lt(k,n),C('count',n,add(k,N(1)),add(c,C('prime',k,N(2)))),c))
 make(d,'check',['n'],I(eq(n,n),C('count',n,N(2),N(0)),N('false')))
 return d
def doc(d):return {'program':{'entry':'check','definitions':d},'declarations':[],'builtin_pool':['empty','none'],'pool':{'zero':0,'one':1,'two':2,'three':3,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'false':['case','truth',2,0,'empty']}}
if __name__=='__main__':
 for path,d in [(sys.argv[1],packed()),(sys.argv[2],trial())]:
  Path(path).write_text(json.dumps(doc(d),indent=2)+'\n')
  print(path,len(d),'definitions',sum(len(a['sites']) for a in d.values()),'sites')
