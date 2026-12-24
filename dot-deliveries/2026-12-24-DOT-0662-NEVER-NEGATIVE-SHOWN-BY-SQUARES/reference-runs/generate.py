"""Generate fixed E4 resolved mathematical checker. Flat tuples, no host-side arithmetic evidence."""
import json
from pathlib import Path
def L(x): return ('local',x)
def N(x): return ('literal','n'+str(x))
def B(b):return ('literal','yes' if b else 'no')
def C(f,*a):return ('call',f,a)
def A(op,x,y):return ('prim',op,(x,y))
def G(x,i):return ('get',x,i if isinstance(i,tuple) else N(i))
def Z(x):return ('length',x)
def T(*a):return ('tuple',a)
def Let(x,v,b):return ('let',x,v,b)
def Case(x,ch,arms,default):return ('case_of',x,ch,arms,default)
def If(p,y,n):return Case(p,'truth',[(1,y)],n)
def EQ(a,b):return Case(A('compare',a,b),'order',[(1,B(True))],B(False))
def LT(a,b):return Case(A('compare',a,b),'order',[(0,B(True))],B(False))
def AND(*xs):
 if not xs:return B(True)
 return If(xs[0],AND(*xs[1:]),B(False))
def OR(*xs):
 if not xs:return B(False)
 return If(xs[0],B(True),OR(*xs[1:]))
def add(x,y):return A('add',x,y)
def mul(x,y):return A('mul',x,y)
def plus(i):return add(i,N(1))
def eq(a,b):return EQ(a,b)
def lt(a,b):return LT(a,b)
def v(name):return L(name)
defs={}
def D(name,ps,body):
 ps=ps.split();sites={};ct=0
 def go(e,env):
  nonlocal ct
  ct+=1;s='s'+str(ct); op=e[0]
  if op=='local':node=[op,env[e[1]]]
  elif op=='literal':node=list(e)
  elif op in ('call','prim'):node=[op,e[1],[go(x,env) for x in e[2]]]
  elif op=='tuple':node=[op,[go(x,env) for x in e[1]]]
  elif op=='get':node=[op,go(e[1],env),go(e[2],env)]
  elif op=='length':node=[op,go(e[1],env)]
  elif op=='let':node=[op,go(e[2],env),go(e[3],dict(env,**{e[1]:name+'.'+s}))]
  elif op=='case_of':node=[op,go(e[1],env),e[2],[[k,go(a,env)] for k,a in e[3]],go(e[4],env)]
  else:raise ValueError(op)
  sites[s]=node;return s
 root=go(body,{p:name+'.'+p for p in ps});defs[name]={'parameters':ps,'root':root,'sites':sites}
x,y,n,i,j,k,p,q,w,e,s,t,d=map(v,'x y n i j k p q w e s t d'.split())
def loopdone(i,x):return eq(i,Z(x))
def coeff(x):return G(x,1)
def ex(x):return G(x,0)
def at(x,i):return G(x,i)
def nextcall(f,*a):return C(f,*a)
D('nat','x',eq(x,x))
D('vecOK','n x i',If(eq(i,n),B(True),AND(C('nat',G(x,i)),C('vecOK',n,x,plus(i)))))
D('vecEQ','n x y i',If(eq(i,n),B(True),AND(eq(G(x,i),G(y,i)),C('vecEQ',n,x,y,plus(i)))))
D('lex','n x y i',If(eq(i,n),B(False),If(lt(G(x,i),G(y,i)),B(True),If(eq(G(x,i),G(y,i)),C('lex',n,x,y,plus(i)),B(False)))))
D('pairOK','x',AND(eq(Z(x),N(2)),C('nat',G(x,0)),C('nat',G(x,1)),OR(AND(eq(G(x,0),N(0)),lt(N(0),G(x,1))),AND(eq(G(x,1),N(0)),lt(N(0),G(x,0))))))
D('termOK','n x',AND(eq(Z(x),N(2)),eq(Z(ex(x)),n),C('vecOK',n,ex(x),N(0)),C('pairOK',coeff(x))))
D('canonPoly','n p i',If(loopdone(i,p),B(True),Let('t',at(p,i),AND(C('termOK',n,t),If(eq(i,N(0)),B(True),C('lex',n,ex(at(p,A('sub',i,N(1)))),ex(t),N(0))),C('canonPoly',n,p,plus(i))))))
D('weightsOK','n w i',If(loopdone(i,w),B(True),Let('t',at(w,i),AND(eq(Z(t),N(2)),lt(N(0),G(t,0)),C('canonPoly',n,G(t,1),N(0)),C('weightsOK',n,w,plus(i))))))
D('keysOK','n k i',If(loopdone(i,k),B(True),Let('t',at(k,i),AND(eq(Z(t),n),C('vecOK',n,t,N(0)),If(eq(i,N(0)),B(True),C('lex',n,at(k,A('sub',i,N(1))),t,N(0))),C('keysOK',n,k,plus(i))))))
D('hasKey','n k e i',If(loopdone(i,k),B(False),OR(C('vecEQ',n,at(k,i),e,N(0)),C('hasKey',n,k,e,plus(i)))))
D('coversP','n p k i',If(loopdone(i,p),B(True),AND(C('hasKey',n,k,ex(at(p,i)),N(0)),C('coversP',n,p,k,plus(i)))))
D('sumEQ','n x y e i',If(eq(i,n),B(True),AND(eq(add(G(x,i),G(y,i)),G(e,i)),C('sumEQ',n,x,y,e,plus(i)))))
D('hasSum','n k x y i',If(loopdone(i,k),B(False),OR(C('sumEQ',n,x,y,at(k,i),N(0)),C('hasSum',n,k,x,y,plus(i)))))
D('coversPairs','n q k i j',If(loopdone(i,q),B(True),If(loopdone(j,q),C('coversPairs',n,q,k,plus(i),N(0)),AND(C('hasSum',n,k,ex(at(q,i)),ex(at(q,j)),N(0)),C('coversPairs',n,q,k,i,plus(j))))))
D('coversW','n w k i',If(loopdone(i,w),B(True),AND(C('coversPairs',n,G(at(w,i),1),k,N(0),N(0)),C('coversW',n,w,k,plus(i)))))
D('addPair','x y',T(add(G(x,0),G(y,0)),add(G(x,1),G(y,1))))
D('mulPair','x y',T(add(mul(G(x,0),G(y,0)),mul(G(x,1),G(y,1))),add(mul(G(x,0),G(y,1)),mul(G(x,1),G(y,0)))))
D('scalePair','x d',T(mul(G(x,0),d),mul(G(x,1),d)))
# Accumulate pairs over the target and all ordered products. Accumulators retain noncanonical positive and negative sums.
D('coeffP','n p e i',If(loopdone(i,p),T(N(0),N(0)),If(C('vecEQ',n,ex(at(p,i)),e,N(0)),coeff(at(p,i)),C('coeffP',n,p,e,plus(i)))))
D('coeffQ','n q e i j s',If(loopdone(i,q),s,If(loopdone(j,q),C('coeffQ',n,q,e,plus(i),N(0),s),Let('t',If(C('sumEQ',n,ex(at(q,i)),ex(at(q,j)),e,N(0)),C('addPair',s,C('mulPair',coeff(at(q,i)),coeff(at(q,j)))),s),C('coeffQ',n,q,e,i,plus(j),t)))))
D('coeffW','n w e i s',If(loopdone(i,w),s,Let('t',at(w,i),Let('x',C('coeffQ',n,G(t,1),e,N(0),N(0),T(N(0),N(0))),Let('y',C('addPair',s,C('scalePair',x,G(t,0))),C('coeffW',n,w,e,plus(i),y))))))
D('samePair','x y',eq(add(G(x,0),G(y,1)),add(G(x,1),G(y,0))))
D('allEqual','n p w k i',If(loopdone(i,k),B(True),Let('e',at(k,i),AND(C('samePair',C('coeffP',n,p,e,N(0)),C('coeffW',n,w,e,N(0),T(N(0),N(0)))),C('allEqual',n,p,w,k,plus(i))))))
D('main','s',AND(eq(Z(s),N(5)),Let('n',G(s,0),Let('d',G(s,1),Let('p',G(s,2),Let('w',G(s,3),Let('k',G(s,4),AND(C('nat',n),lt(N(0),d),C('canonPoly',n,p,N(0)),C('weightsOK',n,w,N(0)),C('keysOK',n,k,N(0)),C('coversP',n,p,k,N(0)),C('coversW',n,w,k,N(0)),C('allEqual',n,p,w,k,N(0))))))))))
pool={**{'n'+str(i):i for i in range(6)},'empty':['tuple',[]],'no':['case','truth',2,0,'empty'],'yes':['case','truth',2,1,'empty']}
if __name__=='__main__':
 Path(__file__).with_name('program.json').write_text(json.dumps({'program':{'entry':'main','definitions':defs},'declarations':[],'builtin_pool':[],'pool':pool},separators=(',',':'))+'\n')
