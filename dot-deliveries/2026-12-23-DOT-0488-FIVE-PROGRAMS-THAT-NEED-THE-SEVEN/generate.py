import json,pathlib
D=pathlib.Path(__file__).parent
# AST values: strings locals, int literals; list nodes.
def prim(op,a,b):return ('prim',op,a,b)
def add(a,b):return prim('add',a,b)
def sub(a,b):return prim('sub',a,b)
def mul(a,b):return prim('mul',a,b)
def div(a,b):return prim('divmod',a,b)
def get(a,i):return ('get',a,i)
def length(a):return ('length',a)
def call(f,*xs):return ('call',f,*xs)
def let(v,x,b):return ('let',v,x,b)
Y=('answer',1);N=('answer',0)
def guard(a,b,tags,body,other=N):return ('guard',a,b,tags,body,other)
def eq(a,b,body,other=N):return guard(a,b,[1],body,other)
def gt(a,b,body):return guard(a,b,[2],body)
def lt(a,b,body):return guard(a,b,[0],body)
def nat(vars,b):
 for v in reversed(vars):b=eq(v,v,b)
 return b
def binds(names,b):
 for i,v in reversed(list(enumerate(names))):b=let(v,get('arg',i),b)
 return eq(length('arg'),len(names),b)
def pack(name,defs):
 pool={}; valrefs={}
 def intern(x):
  if isinstance(x,list):v=['tuple',[intern(y) for y in x]]
  else:v=x
  k=json.dumps(v,separators=(',',':'))
  if k not in valrefs:
   r='p'+str(len(pool));valrefs[k]=r;pool[r]=v
  return valrefs[k]
 out={}
 for f,(params,body) in defs.items():
  sites={}
  def walk(e,env):
   s='s'+str(len(sites));sites[s]=None
   w=lambda x:walk(x,env)
   if type(e)==int:n=['literal',intern(e)]
   elif type(e)==str:n=['local',env[e]]
   elif e[0]=='answer':n=['case','truth',e[1],walk(('empty',),env)]
   elif e[0]=='empty':n=['literal',intern([])]
   elif e[0]=='prim':n=['prim',e[1],[w(e[2]),w(e[3])]]
   elif e[0]=='length':n=['length',w(e[1])]
   elif e[0]=='get':n=['get',w(e[1]),w(e[2])]
   elif e[0]=='call':n=['call',e[1],[w(x) for x in e[2:]]]
   elif e[0]=='let':n=['let',w(e[2]),walk(e[3],dict(env,**{e[1]:f+'.'+s}))]
   elif e[0]=='guard':
    n=['case_of',w(prim('compare',e[1],e[2])),'order',[[i,w(e[4])] for i in e[3]],w(e[5])]
   else:raise ValueError(e)
   sites[s]=n;return s
  root=walk(body,{p:f+'.'+p for p in params});out[f]={'parameters':params,'root':root,'sites':sites}
 return {'entry':'main','definitions':out},pool,intern
# GCD Bezout: a*(u-v)+b*(s-t)=g; divisibility both.
names='a b g u v s t'.split()
G=binds(names,nat(names,gt('g',0,let('A',div('a','g'),let('B',div('b','g'),eq(get('A',1),0,eq(get('B',1),0,eq(add(mul('a','u'),mul('b','s')),add('g',add(mul('a','v'),mul('b','t'))),Y))))))))
# CRT normalized residues, two moduli and one solution.
names='m n r s x'.split()
C=binds(names,nat(names,gt('m',0,gt('n',0,lt('r','m',lt('s','n',let('A',div('x','m'),let('B',div('x','n'),eq(get('A',1),'r',eq(get('B',1),'s',Y))))))))))
names='n a b c d'.split()
F=binds(names,nat(names,eq('n',add(add(mul('a','a'),mul('b','b')),add(mul('c','c'),mul('d','d'))),Y)))
# Pell loop: current convergent p/q, previous pp/qq; complete quotient m/z/a.
# Check exact +1 first; if reached, candidate must match; otherwise continue budget k.
params='d a0 x y k m z a p q pp qq'.split()
L=eq(mul('p','p'),add(mul('d',mul('q','q')),1),eq('p','x',eq('q','y',Y)),
     gt('k',0,let('mm',sub(mul('z','a'),'m'),
     lt(mul('mm','mm'),'d',let('V',div(sub('d',mul('mm','mm')),'z'),
     eq(get('V',1),0,let('zz',get('V',0),gt('zz',0,
     let('A',div(add('a0','mm'),'zz'),let('aa',get('A',0),
     call('loop','d','a0','x','y',sub('k',1),'mm','zz','aa',add(mul('aa','p'),'pp'),add(mul('aa','q'),'qq'),'p','q')))))))))))
names='d a0 x y k'.split()
P=binds(names,nat(names,gt('d',1,lt(mul('a0','a0'),'d',lt('d',mul(add('a0',1),add('a0',1)),gt('x',0,gt('y',0,call('loop','d','a0','x','y','k',0,1,'a0','a0',1,1,0))))))))
# Disjoint exhaustive partition of lowest k bit positions. x and y have no overlap.
names='k x y mask'.split()
B=binds(names,nat(names,eq('mask',sub(prim('shl',1,'k'),1),eq(prim('and','x','y'),0,eq(prim('or','x','y'),'mask',eq(prim('xor','x','y'),'mask',eq(prim('shr','mask','k'),0,Y)))))))
large=2**128+51
A=2**100+1; bb=2**100+2; g=2**50+27
v=(1<<200)-1; even=sum(1<<i for i in range(0,200,2))
cases={
'gcd':({'main':(['arg'],G)},[[30,21,3,0,2,3,0],[A*g,bb*g,g,0,1,1,0],[30,21,3,0,2,2,0]]),
'crt':({'main':(['arg'],C)},[[3,5,2,3,8],[large,large+2,123,456,123+large*((456-123)*pow(large,-1,large+2)%(large+2))],[3,5,2,3,9]]),
'four':({'main':(['arg'],F)},[[30,1,2,3,4],[sum(i*i for i in [A,bb,large,large+1]),A,bb,large,large+1],[30,1,2,3,5]]),
'pell':({'main':(['arg'],P),'loop':(params,L)},[[2,1,3,2,2],[61,7,1766319049,226153980,30],[2,1,17,12,6]]),
'partition':({'main':(['arg'],B)},[[4,5,10,15],[200,even,v^even,v],[4,5,11,15]])}
for name,(defs,rows) in cases.items():
 p,pool,intern=pack(name,defs); folder=D/name;folder.mkdir(exist_ok=True)
 (folder/'program.json').write_text(json.dumps({'program':p,'pool':pool,'declarations':[],'builtin_pool':[]},indent=2)+'\n')
 for label,row in zip(('small','large','wrong'),rows):
  inp=intern(row); doc=dict(batch='card0488',start=name+'-'+label,context=dict(admission='cert',admission_map='map',build='proposal-unqualified',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program=name,schedule='no-external-interruption',scope='serial-root'),program=p,pool=pool.copy(),declarations=[],builtin_pool=[],admissions={'input':inp},offered=['input'],grant={'W':10**12,'C':10**10},selection=['main','entry',1])
  # prune unused pool entries from other cases? catalogue naturals valid, but preserve only current input + literals.
  keep=set()
  def mark(r):
   if r in keep:return
   keep.add(r);v=pool[r]
   if isinstance(v,list):
    for child in v[1]:mark(child)
  mark(inp)
  for f in p['definitions'].values():
   for s in f['sites'].values():
    if s[0]=='literal':mark(s[1])
  doc['pool']={r:pool[r] for r in pool if r in keep}
  (folder/(label+'.json')).write_text(json.dumps(doc,separators=(',',':'))+'\n')
  (folder/(label+'-data.json')).write_text(json.dumps(row)+'\n')
