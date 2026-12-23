"""Candidate E3 source AST, document emitter, faithful fully-funded tariff model."""
from functools import lru_cache
import itertools,json,sys
from pathlib import Path
D={}
def define(name,params,body): D[name]=(params.split(),body)
def call(f,*a): return ('call',f,a)
def add(a,b): return ('prim','add',a,b)
def sub(a,b): return ('prim','sub',a,b)
def get(a,i): return ('get',a,i)
def length(a): return ('length',a)
def let(x,a,b): return ('let',x,a,b)
def cmp(a,b,l,e,g): return ('cmp',a,b,l,e,g)
def eq(a,b,t,f=0): return cmp(a,b,f,t,f)
def lt(a,b,t,f=0): return cmp(a,b,t,f,f)
def nonzero(a,t,f=0): return eq(a,0,f,t)
F=call; A=add; S=sub; G=get; L=length; T=let; E=eq; B=lt; N=nonzero; Q=cmp
define('tri','n',E('n',0,0,A(S('n',1),F('tri',S('n',1)))))
define('mul','a b',E('b',0,0,A('a',F('mul','a',S('b',1)))))
define('fact','n',E('n',0,1,F('mul','n',F('fact',S('n',1)))))
define('powtwo','n',E('n',0,1,T('p',F('powtwo',S('n',1)),A('p','p'))))
define('quot','a b q',E('a',0,'q',B('a','b',0,F('quot',S('a','b'),'b',A('q',1)))))
define('lex','a b i m',E('i','m',1,Q(G('a','i'),G('b','i'),0,F('lex','a','b',A('i',1),'m'),2)))
define('distinctBefore','p x j i',E('j','i',1,E(G('p','j'),'x',0,F('distinctBefore','p','x',A('j',1),'i'))))
define('permValues','p n i',E('i','n',1,T('x',G('p','i'),B('x','n',N(F('distinctBefore','p','x',0,'i'),F('permValues','p','n',A('i',1)))))))
define('permOK','p n',E(L('p'),'n',F('permValues','p','n',0)))
define('prefix','n x',E('x',0,0,A(S('n','x'),F('prefix','n',S('x',1)))))
define('index','n x y',B('x','y',A(F('prefix','n','x'),S(S('y','x'),1)),A(F('prefix','n','y'),S(S('x','y'),1))))
define('routeWalk','p r n i j k',E('i','n',1,E('j','n',F('routeWalk','p','r','n',A('i',1),A('i',2),'k'),E(G('r','k'),F('index','n',G('p','i'),G('p','j')),F('routeWalk','p','r','n','i',A('j',1),A('k',1))))))
# The final i=n-1,j=n step must finish rather than form j=n+1 before i=n.
# The i=n check above makes the next call return immediately.
define('routeOK','p r n m',E(L('r'),'m',F('routeWalk','p','r','n',0,1,0)))
define('catRows','p r n m i z',
 E('i','z',1,T('pi',G('p','i'),T('ri',G('r','i'),
  N(F('permOK','pi','n'),N(F('routeOK','pi','ri','n','m'),
   E('i',0,F('catRows','p','r','n','m',A('i',1),'z'),
     E(F('lex',G('p',S('i',1)),'pi',0,'n'),0,F('catRows','p','r','n','m',A('i',1),'z')))))))))
define('catOK','p r n m',
 T('z',F('fact','n'),E(L('p'),'z',E(L('r'),'z',F('catRows','p','r','n','m',0,'z')))))
define('bitsOK','g i m',E('i','m',1,B(G('g','i'),2,F('bitsOK','g',A('i',1),'m'))))
define('graphRows','a m i z',
 E('i','z',1,T('g',G('a','i'),E(L('g'),'m',N(F('bitsOK','g',0,'m'),
  E('i',0,F('graphRows','a','m',A('i',1),'z'),
    E(F('lex',G('a',S('i',1)),'g',0,'m'),0,F('graphRows','a','m',A('i',1),'z'))))))))
define('routeCmp','g r i m',
 E('i','m',1,Q(G('g','i'),G('g',G('r','i')),0,F('routeCmp','g','r',A('i',1),'m'),2)))
# Returns 0 if a strictly smaller image exists; otherwise count of fixing permutations.
define('stabilizer','g rs m i n z',
 E('i','n','z',Q(F('routeCmp','g',G('rs','i'),0,'m'),1,
    F('stabilizer','g','rs','m',A('i',1),'n','z'),
    F('stabilizer','g','rs','m',A('i',1),'n',A('z',1)),0)))
define('countNormal','a rs m i z total',
 E('i','z','total',E(F('stabilizer',G('a','i'),'rs','m',0,L('rs'),0),0,
   F('countNormal','a','rs','m',A('i',1),'z','total'),
   F('countNormal','a','rs','m',A('i',1),'z',A('total',1)))))
define('canonical','x',E(L('x'),4,
 T('n',G('x',0),T('p',G('x',1),T('r',G('x',2),T('a',G('x',3),T('m',F('tri','n'),
 N(F('catOK','p','r','n','m'),T('z',F('powtwo','m'),E(L('a'),'z',
   N(F('graphRows','a','m',0,'z'),F('countNormal','a','r','m',0,'z',0))))))))))))
# Cycle minimum: if current returns to i success; if smaller fail; else continue.
define('cycleMin','r i current',
 Q('current','i',0,1,F('cycleMin','r','i',G('r','current'))))
define('cycles','r m i z',
 E('i','m','z',F('cycles','r','m',A('i',1),A('z',F('cycleMin','r','i',G('r','i'))))))
define('fixedSum','rs m i z total',
 E('i','z','total',F('fixedSum','rs','m',A('i',1),'z',
 A('total',F('powtwo',F('cycles',G('rs','i'),'m',0,0))))))
define('burnside','x',E(L('x'),3,
 T('n',G('x',0),T('p',G('x',1),T('r',G('x',2),T('m',F('tri','n'),
 N(F('catOK','p','r','n','m'),T('z',L('r'),F('quot',F('fixedSum','r','m',0,'z',0),'z',0)))))))))
define('cover','a rs m i z total target',
 E('i','z',E('total','target','z'),T('s',F('stabilizer',G('a','i'),'rs','m',0,L('rs'),0),
 N('s',F('cover','a','rs','m',A('i',1),'z',A('total',F('quot',L('rs'),'s',0)),'target')))))
define('certify','x',E(L('x'),4,
 T('n',G('x',0),T('p',G('x',1),T('r',G('x',2),T('a',G('x',3),T('m',F('tri','n'),
 N(F('catOK','p','r','n','m'),T('z',L('a'),
   N(F('graphRows','a','m',0,'z'),F('cover','a','r','m',0,'z',0,F('powtwo','m'))))))))))))
# Memoized semantic summaries: charge all reached expression events; no paid event omitted.
def bits(x):return max(1,x.bit_length())
def plus(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
READ=(1,0,1)
ZERO=(0,0,0)
misses=0
@lru_cache(maxsize=20000)
def invoke(f,args):
 global misses
 misses+=1
 if misses>10_000_000: raise RuntimeError('CAPPED model cache misses')
 pars,body=D[f]
 assert len(pars)==len(args)
 return evaluate(body,dict(zip(pars,args)))
def evaluate(e,env):
 if type(e)==int:return e,READ
 if type(e)==str:return env[e],READ
 k=e[0]
 if k=='call':
  vals=[];p=READ
  for ch in e[2]:
   v,q=evaluate(ch,env);vals.append(v);p=plus(p,q)
  v,q=invoke(e[1],tuple(vals));return v,plus(p,q)
 if k=='let':
  x,p=evaluate(e[2],env);en=env.copy();en[e[1]]=x
  y,q=evaluate(e[3],en);return y,plus(p,q)
 if k=='length':
  x,p=evaluate(e[1],env);v=len(x);d=bits(v);return v,plus(p,(1+d,d,1))
 if k=='get':
  x,p=evaluate(e[1],env);i,q=evaluate(e[2],env);return x[i],plus(plus(p,q),(2+bits(i),0,1))
 if k in ('prim','cmp'):
  idx=2 if k=='prim' else 1
  a,p=evaluate(e[idx],env);b,q=evaluate(e[idx+1],env)
  p=plus(p,q);aw,bw=bits(a),bits(b);m=max(aw,bw);pwidth=bits(2*(aw+bw+2))
  if k=='cmp':
   c=(0 if a<b else 1 if a==b else 2)
   p=plus(p,(aw+bw+4+4*pwidth+(2*m if aw==bw else 0),2,1))
   v,q=evaluate(e[3+c],env);return v,plus(p,q)
  if e[1]=='add':v=a+b;w=aw+bw+3*(m+1)+4*pwidth
  else:v=max(0,a-b);w=aw+bw+aw+2*(m+1)+4*pwidth
  return v,plus(p,(w,bits(v),1))
 raise ValueError(e)
def run(entry,x):
 global misses
 invoke.cache_clear();misses=0
 v,p=invoke(entry,(x,));return v,plus(READ,p),misses
# Document emission, all generated sites have fresh names and exact lexical scope.
def closure(entry):
 found=set()
 def walk(f):
  if f in found:return
  found.add(f)
  def visit(e):
   if type(e)!=tuple:return
   if e[0]=='call':
    walk(e[1]);[visit(c) for c in e[2]]
   elif e[0]=='let':visit(e[2]);visit(e[3])
   elif e[0]=='prim':[visit(c) for c in e[2:]]
   else:[visit(c) for c in e[1:]]
  visit(D[f][1])
 walk(entry);return [f for f in D if f in found]
def make_doc(entry,x,price,label):
 pool={};labels={}
 def intern(v):
  if v in labels:return labels[v]
  node=v if type(v)==int else ['tuple',[intern(y) for y in v]]
  name='v'+str(len(labels));labels[v]=name;pool[name]=node;return name
 source={}
 for f in closure(entry):
  pars,body=D[f];sites={};counter=0
  def emit(e,env):
   nonlocal counter
   counter+=1;s='s'+str(counter);sites[s]=None
   if type(e)==int:node=['literal',intern(e)]
   elif type(e)==str:node=['local',env[e]]
   else:
    k=e[0]
    if k=='call':node=['call',e[1],[emit(c,env) for c in e[2]]]
    elif k=='let':
     a=emit(e[2],env);en=env.copy();en[e[1]]=f+'.'+s
     node=['let',a,emit(e[3],en)]
    elif k=='prim':node=['prim',e[1],[emit(c,env) for c in e[2:]]]
    elif k=='cmp':
     counter+=1;subject='s'+str(counter);sites[subject]=None
     sites[subject]=['prim','compare',[emit(e[1],env),emit(e[2],env)]]
     node=['case_of',subject,'order',[[i,emit(c,env)] for i,c in enumerate(e[3:])],None]
    else:node=[k,*[emit(c,env) for c in e[1:]]]
   sites[s]=node;return s
  root=emit(body,{p:f+'.'+p for p in pars})
  source[f]={'parameters':pars,'sites':sites,'root':root}
 ref=intern(x);empty=intern(());none='none'
 pool[none]=['case','option',2,0,empty]
 return {'batch':'dot0278','start':label,'context':{'admission':'A0','admission_map':'A0','build':'H0','descriptors':{'canonical':'K0','hash':'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e','profile':'a3b-pair'},'export':'b','program':entry,'schedule':'no-external-interruption','scope':'serial-root'},
 'pool':pool,'admissions':{'offer':ref},'offered':['offer'],'grant':{'W':price[0],'C':price[1]},'declarations':[],'program':{'entry':entry,'definitions':source},'selection':[entry,'entry',1],'builtin_pool':[empty,none]}
def readable(e):
 if type(e)!=tuple:return str(e)
 k=e[0]
 if k=='call':return e[1]+'('+', '.join(map(readable,e[2]))+')'
 if k=='let':return 'let '+e[1]+' = '+readable(e[2])+' in '+readable(e[3])
 if k=='cmp':return 'case compare('+readable(e[1])+', '+readable(e[2])+') of <:'+readable(e[3])+' | =:'+readable(e[4])+' | >:'+readable(e[5])
 if k=='prim':return e[1]+'('+', '.join(map(readable,e[2:]))+')'
 return k+'('+', '.join(map(readable,e[1:]))+')'
def text_program():
 return '\n'.join(f'{name}({", ".join(pars)}) = {readable(body)}' for name,(pars,body) in D.items())
if __name__=='__main__':print(text_program())
