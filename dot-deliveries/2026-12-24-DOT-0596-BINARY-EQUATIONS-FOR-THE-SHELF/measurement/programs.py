"""Generate exact frozen JSON programs; no evaluator calls or external modules."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
# DSL: strings that name bound variables, ints pooled naturals, tuples nodes.
def P(op,a,b):return ('prim',op,a,b)
def C(f,*xs):return ('call',f,*xs)
def L(x):return ('len',x)
def G(x,i):return ('get',x,i)
def B(x,a,b):return ('if',x,a,b)
def T(v,x,body):return ('let',v,x,body)
def A(op,x,y):return C(op,x,y)
def add(x,y):return P('add',x,y)
def sub(x,y):return P('sub',x,y)
def eq(x,y):return A('eq',x,y)
def le(x,y):return A('le',x,y)
def lt(x,y):return A('lt',x,y)
def i1(x):return add(x,1)
def xm(x,y):return P('xor',x,y)
def bm(x,y):return P('and',x,y)
def sh(x,y):return P('shl',x,y)
def sr(x,y):return P('shr',x,y)
NO=('lit','false');YES=('lit','true');SAT=('lit','sat');UNSAT=('lit','unsat')
def all_(tests,yes=YES):
 for h in reversed(tests):yes=B(h,yes,NO)
 return yes
def cmp(i,j,k):return ('compareCase',P('compare','a','b'),[YES if q else NO for q in (i,j,k)])
def base():
 return [('eq',['a','b'],cmp(0,1,0)),('le',['a','b'],cmp(1,1,0)),('lt',['a','b'],cmp(1,0,0))]
def packed():
 d=base()
 d += [
 ('rowsValid',['G','m','i','lim'],
    B(lt('i','m'),B(lt(G('G','i'),'lim'),C('rowsValid','G','m',i1('i'),'lim'),NO),YES)),
 ('parityLoop',['n','v','a'],
    B(eq('n',0),'a',C('parityLoop',sub('n',1),sr('v',1),xm('a',bm('v',1))))),
 ('sat',['G','m','n','w','i'],
    B(lt('i','m'),T('r',G('G','i'),B(eq(C('parityLoop','n',bm('r','w'),0),bm(sr('r','n'),1)),
       C('sat','G','m','n','w',i1('i')),NO)),SAT)),
 ('unsat',['G','m','n','w','i','a'],
    B(lt('i','m'),T('next',B(eq(bm('w',1),1),xm('a',G('G','i')),'a'),
       C('unsat','G','m','n',sr('w',1),i1('i'),'next')),B(eq('a',sh(1,'n')),UNSAT,NO))),
 ('main',['p'],
    B(eq(L('p'),4),
      T('n',G('p',0),T('G',G('p',1),T('mode',G('p',2),T('w',G('p',3),T('m',L('G'),
      all_([le(0,'n'),le(0,'m'),le(0,'w'),C('rowsValid','G','m',0,sh(1,i1('n')))],
        B(eq('mode',0),B(lt('w',sh(1,'n')),C('sat','G','m','n','w',0),NO),
        B(eq('mode',1),B(lt('w',sh(1,'m')),C('unsat','G','m','n','w',0,0),NO),NO)))))))),NO))]
 return d
def tuplebits(edition):
 d=base()
 xor = xm('a','b') if edition==4 else B(eq('a','b'),0,1)
 d += [
 ('xor',['a','b'],xor),
 ('vecScan',['v','n','i'],B(lt('i','n'),B(le(G('v','i'),1),C('vecScan','v','n',i1('i')),NO),YES)),
 ('vec',['v','n'],B(eq(L('v'),'n'),C('vecScan','v','n',0),NO)),
 ('rowsValid',['G','m','i','n'],
   B(lt('i','m'),B(C('vec',G('G','i'),'n'),C('rowsValid','G','m',i1('i'),'n'),NO),YES)),
 ('parityLoop',['n','r','w','i','a'],
   B(lt('i','n'),T('next',B(eq(G('w','i'),1),C('xor','a',G('r','i')),'a'),
      C('parityLoop','n','r','w',i1('i'),'next')),'a')),
 ('sat',['G','m','n','w','i'],
   B(lt('i','m'),T('r',G('G','i'),B(eq(C('parityLoop','n','r','w',0,0),G('r','n')),
      C('sat','G','m','n','w',i1('i')),NO)),SAT)),
 ('colParity',['G','m','w','j','i','a'],
   B(lt('i','m'),T('next',B(eq(G('w','i'),1),C('xor','a',G(G('G','i'),'j')),'a'),
      C('colParity','G','m','w','j',i1('i'),'next')),'a')),
 ('unsat',['G','m','n','w','j'],
   B(lt('j','n'),B(eq(C('colParity','G','m','w','j',0,0),0),C('unsat','G','m','n','w',i1('j')),NO),
      B(eq(C('colParity','G','m','w','n',0,0),1),UNSAT,NO))),
 ('main',['p'],
   B(eq(L('p'),4),
      T('n',G('p',0),T('G',G('p',1),T('mode',G('p',2),T('w',G('p',3),T('m',L('G'),
      all_([le(0,'n'),le(0,'m'),C('rowsValid','G','m',0,i1('n'))],
        B(eq('mode',0),B(C('vec','w','n'),C('sat','G','m','n','w',0),NO),
        B(eq('mode',1),B(C('vec','w','m'),C('unsat','G','m','n','w',0),NO),NO)))))))),NO))]
 return d
def graph(defs):
 pool={'zero':0,'one':1,'two':2,'three':3,'four':4,'empty':['tuple',[]],
       'false':['case','truth',2,0,'empty'],'true':['case','truth',2,1,'empty'],
       'sat':['case','linear',2,0,'empty'],'unsat':['case','linear',2,1,'empty']}
 numbers={0:'zero',1:'one',2:'two',3:'three',4:'four'}
 result={}
 for name,params,body in defs:
  sites={}
  def go(t,env):
   s='s'+str(len(sites));sites[s]=None
   if isinstance(t,int):a=['literal',numbers[t]]
   elif isinstance(t,str):a=['local',env[t]]
   elif t[0]=='lit':a=['literal',t[1]]
   elif t[0]=='prim':a=['prim',t[1],[go(t[2],env),go(t[3],env)]]
   elif t[0]=='call':a=['call',t[1],[go(x,env) for x in t[2:]]]
   elif t[0]=='len':a=['length',go(t[1],env)]
   elif t[0]=='get':a=['get',go(t[1],env),go(t[2],env)]
   elif t[0]=='let':a=['let',go(t[2],env),go(t[3],{**env,t[1]:name+'.'+s})]
   elif t[0]=='if':a=['case_of',go(t[1],env),'truth',[[0,go(t[3],env)],[1,go(t[2],env)]],None]
   elif t[0]=='compareCase':a=['case_of',go(t[1],env),'order',[[i,go(x,env)] for i,x in enumerate(t[2])],None]
   else:raise TypeError(t)
   sites[s]=a;return s
  root=go(body,{p:name+'.'+p for p in params})
  result[name]={'parameters':params,'root':root,'sites':sites}
 return {'declarations':[['linear',2]],'builtin_pool':[],'pool':pool,'program':{'entry':'main','definitions':result}}
if __name__=='__main__':
 for name,defs in [('packed-e4',packed()),('tuple-e3',tuplebits(3)),('tuple-e4',tuplebits(4))]:
  p=ROOT/(name+'.json');p.write_text(json.dumps(graph(defs),indent=2,ensure_ascii=False)+'\n');print(name,'defs',len(defs),'bytes',p.stat().st_size)
