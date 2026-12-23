"""E3 finite simplicial homology proof checker, exact bound 0354 residual program."""
from pathlib import Path
from dataclasses import dataclass
import json,hashlib,copy,sys
P=Path(__file__).resolve().parent
SOURCE='dot-deliveries/2026-12-23-DOT-0354-INTEGER-MATRICES-IN-NORMAL-FORM/PROGRAM-snf.json'
PIN=next(r['sha256'] for r in json.loads((P/'INPUT_BINDINGS.json').read_text())['files'] if r['path']==SOURCE)
raw=(P.parent/'inputs'/SOURCE).read_bytes();assert hashlib.sha256(raw).hexdigest()==PIN
OLD=json.loads(raw);D={};LIT={i:n for i,n in enumerate(('zero','one','two','three','four','five','six'))};LIT[()]= 'empty'
for i in range(7,12):LIT[i]='nat'+str(i)
@dataclass(frozen=True)
class Case:
 ch:str;j:int;p:object
NONE=Case('option',0,())
def pack(x):
 if type(x)==int:return x
 if isinstance(x,Case):return {'case':[x.ch,x.j,pack(x.p)]}
 if type(x) in (tuple,list):return [pack(v) for v in x]
 raise TypeError(x)
def unpack(x):
 if type(x)==int:return x
 if type(x)==dict:return Case(x['case'][0],x['case'][1],unpack(x['case'][2]))
 if type(x)==list:return tuple(map(unpack,x))
 raise TypeError(x)
def z(a):return Case('zrow',0,a) if a>=0 else Case('zrow',1,-a-1)
def iz(a):assert isinstance(a,Case) and a.ch=='zrow' and a.j in (0,1) and type(a.p)==int;return a.p if a.j==0 else -a.p-1
def V(x):return ('local',x)
def L(a):return ('literal',a)
def C(n,*a):return ('call',n,a)
def A(a,b):return ('prim','add',a,b)
def S(a,b):return ('prim','sub',a,b)
def cmp(a,b):return ('prim','compare',a,b)
def get(a,b):return ('get',a,b if type(b)!=int else L(b))
def length(a):return ('length',a)
def let(n,a,b):return ('let',n,a,b)
def lets(xs,b):
 for n,a in reversed(xs):b=let(n,a,b)
 return b
def tup(*a):return ('tuple',a)
def tag(ch,j,p):return ('case',ch,j,p)
def case(a,ch,*arms):return ('caseof',a,ch,arms)
Z,O,T=L(0),L(1),L(2);E=L(())
def eq(a,b,y=O,n=Z):return case(cmp(a,b),'order',(0,None,n),(1,None,y),(2,None,n))
def lt(a,b,y=O,n=Z):return case(cmp(a,b),'order',(0,None,y),(1,None,n),(2,None,n))
def gates(xs,b=O,n=Z):
 for x in reversed(xs):b=eq(x,O,b,n)
 return b
def inc(x):return A(x,O)
def nat(x):return C('z_isnat',x)
def shape(x,n):return eq(length(x),n)
def zg(a):return tag('zrow',0,a)
Z0=zg(Z);Z1=zg(O);ZM=tag('zrow',1,Z)
def zeq(a,b,y=O,n=Z):return case(C('cmp',a,b),'order',(0,None,n),(1,None,y),(2,None,n))
def F(n,ps,b):D[n]=(ps.split(),b)
def v(*s):return tuple(map(V,s))
def at(n,i):return get(V(n),i)
def rec(n,*xs):return C(n,*xs)
# Validate lexicographic strict edges/triangles, face IDs and ∂² by exact incidence.
x,y,a,b=v('x','y','a','b')
F('lex2','x y',lt(get(x,0),get(y,0),O,eq(get(x,0),get(y,0),lt(get(x,1),get(y,1)),Z)))
F('lex3','x y',lt(get(x,0),get(y,0),O,eq(get(x,0),get(y,0),lt(get(x,1),get(y,1),O,eq(get(x,1),get(y,1),lt(get(x,2),get(y,2)),Z)),Z)))
F('edgeok','x n',gates([shape(x,T),nat(get(x,0)),nat(get(x,1)),lt(get(x,0),get(x,1)),lt(get(x,1),V('n'))]))
F('faceok','E e id a b',gates([nat(V('id')),lt(V('id'),V('e'))],let('x',get(V('E'),V('id')),gates([eq(get(x,0),a),eq(get(x,1),b)]))))
n,Ed,Tr,e,t,i,j,m,r,c=v('n','E','T','e','t','i','j','m','r','c')
F('edgescan','E e n i',eq(i,e,O,let('x',get(Ed,i),gates([C('edgeok',x,n),eq(i,Z,O,C('lex2',get(Ed,S(i,O)),x))],C('edgescan',Ed,e,n,inc(i))))))
F('triok','x E e n',gates([shape(x,L(6)),nat(get(x,0)),nat(get(x,1)),nat(get(x,2))],lets([('a',get(x,0)),('b',get(x,1)),('c',get(x,2))],gates([lt(a,b),lt(b,c),lt(c,n),C('faceok',Ed,e,get(x,3),a,b),C('faceok',Ed,e,get(x,4),a,c),C('faceok',Ed,e,get(x,5),b,c)]))))
F('triscan','T t E e n i',eq(i,t,O,let('x',get(Tr,i),gates([C('triok',x,Ed,e,n),eq(i,Z,O,C('lex3',get(Tr,S(i,O)),x))],C('triscan',Tr,t,Ed,e,n,inc(i))))))
# Rooted forest: row fields all validated independently, depth strictly decreases.
Fo,nt,h,k,root,dep,par=v('F','nt','h','k','root','dep','par')
F('frow','x n e',gates([shape(x,L(3)),nat(get(x,0)),nat(get(x,1)),nat(get(x,2)),lt(get(x,0),n),lt(get(x,1),n),lt(get(x,2),inc(e))]))
F('fshape','F n e i',eq(i,n,O,gates([C('frow',get(Fo,i),n,e)],C('fshape',Fo,n,e,inc(i)))))
F('parentok','F E e i root dep par',gates([lt(par,e)],let('x',get(Ed,par),let('p',eq(get(x,0),i,get(x,1),eq(get(x,1),i,get(x,0),e)),gates([eq(get(x,0),i,O,eq(get(x,1),i)),eq(get(get(Fo,V('p')),0),root),lt(get(get(Fo,V('p')),1),dep)])))))
F('forestscan','F E e n i',eq(i,n,O,let('x',get(Fo,i),lets([('root',get(x,0)),('dep',get(x,1)),('par',get(x,2))],gates([eq(dep,Z,gates([eq(root,i),eq(par,e)]),C('parentok',Fo,Ed,e,i,root,dep,par))],C('forestscan',Fo,Ed,e,n,inc(i)))))))
F('rootcount','F n i acc',eq(i,n,V('acc'),C('rootcount',Fo,n,inc(i),eq(get(get(Fo,i),1),Z,inc(V('acc')),V('acc')))))
F('ntscan','E e F nt h i k',eq(i,e,eq(k,h),let('x',get(Ed,i),lets([('u',get(Fo,get(x,0))),('w',get(Fo,get(x,1)))],gates([eq(get(V('u'),0),get(V('w'),0))],eq(get(V('u'),2),i,C('ntscan',Ed,e,Fo,nt,h,inc(i),k),eq(get(V('w'),2),i,C('ntscan',Ed,e,Fo,nt,h,inc(i),k),gates([lt(k,h),eq(get(nt,k),i)],C('ntscan',Ed,e,Fo,nt,h,inc(i),inc(k))))))))))
# B=kernel coordinates by coefficients on non-tree edge rows.
M,B,u,w,X,steps,piv,res,claim,roots=v('B','A','u','w','X','steps','piv','res','claim','roots')
F('entryExpected','id tri',eq(V('id'),get(V('tri'),3),Z1,eq(V('id'),get(V('tri'),4),ZM,eq(V('id'),get(V('tri'),5),Z1,Z0))))
F('bscan','A nt T r c i j',eq(i,r,O,eq(j,c,C('bscan',B,nt,Tr,r,c,inc(i),Z),gates([zeq(get(get(B,i),j),C('entryExpected',get(nt,i),get(Tr,j)))],C('bscan',B,nt,Tr,r,c,i,inc(j))))))
# Schur complement at unit p. Factor order and unchanged entries checked exactly.
F('negz','x',case(x,'zrow',(0,'a',eq(V('a'),Z,Z0,tag('zrow',1,S(V('a'),O)))),(1,'a',zg(inc(V('a'))))))
F('changed','a b c p',zeq(b,Z0,a,zeq(c,Z0,a,let('v',C('mul',b,c),C('add',a,zeq(V('p'),Z1,C('negz',V('v')),V('v')))))))
F('skip','i p',lt(i,V('p'),i,inc(i)))
F('schur','A X r c u w p i j',eq(i,S(r,O),O,eq(j,S(c,O),C('schur',B,X,r,c,u,w,V('p'),inc(i),Z),lets([('ii',C('skip',i,u)),('jj',C('skip',j,w))],gates([zeq(get(get(X,i),j),C('changed',get(get(B,V('ii')),V('jj')),get(get(B,V('ii')),w),get(get(B,u),V('jj')),V('p')))],C('schur',B,X,r,c,u,w,V('p'),i,inc(j)))))))
F('equalmat','A X r c i j',eq(i,r,O,eq(j,c,C('equalmat',B,X,r,c,inc(i),Z),gates([zeq(get(get(B,i),j),get(get(X,i),j))],C('equalmat',B,X,r,c,i,inc(j))))))
# Read normalized residual D for exact free ranks and torsion list. SNF checker returns 1.
F('minn','r c',lt(r,c,r,c))
diargs=(V('D'),V('lim'),r,c,roots,claim,V('tor'),inc(i))
advance0=C('diagclaim',*diargs,V('rk'),V('ti'))
advance1=C('diagclaim',*diargs,inc(V('rk')),V('ti'))
advanceT=C('diagclaim',*diargs,inc(V('rk')),inc(V('ti')))
verifyT=gates([lt(V('ti'),length(V('tor'))),eq(get(V('tor'),V('ti')),V('a'))],advanceT)
verifyD=case(V('d'),'zrow',(0,'a',eq(V('a'),Z,advance0,eq(V('a'),O,advance1,verifyT))),(1,None,Z))
finishD=gates([eq(get(claim,0),roots),eq(get(claim,1),S(r,V('rk'))),eq(get(claim,2),S(c,V('rk'))),eq(V('ti'),length(V('tor')))],tag('homology',0,claim))
F('diagclaim','D lim r c roots claim tor i rk ti',eq(i,V('lim'),finishD,let('d',get(get(V('D'),i),i),verifyD)))
F('finish','A r c res claim roots',gates([shape(res,L(10)),eq(get(res,0),r),eq(get(res,1),c),C('snfcheck',res),C('equalmat',B,get(res,2),r,c,Z,Z),shape(claim,L(4)),nat(get(claim,0)),nat(get(claim,1)),nat(get(claim,2)),nat(length(get(claim,3)))],C('diagclaim',get(res,3),C('minn',r,c),r,c,roots,claim,get(claim,3),Z,Z,Z)))
F('reduce','A r c steps nsteps i res claim roots',eq(i,V('nsteps'),C('finish',B,r,c,res,claim,roots),let('x',get(steps,i),gates([shape(x,L(3)),nat(get(x,0)),nat(get(x,1)),lt(get(x,0),r),lt(get(x,1),c)],lets([('u',get(x,0)),('w',get(x,1)),('X',get(x,2)),('p',get(get(B,u),w))],gates([zeq(V('p'),Z1,O,zeq(V('p'),ZM)),C('matok',X,S(r,O),S(c,O)),C('schur',B,X,r,c,u,w,V('p'),Z,Z)],C('reduce',X,S(r,O),S(c,O),steps,V('nsteps'),inc(i),res,claim,roots)))))))
inp=V('input');F('main','input',gates([shape(inp,L(9))],lets([(s,get(inp,j)) for j,s in enumerate(('n','E','T','F','nt','A','steps','res','claim'))],lets([('e',length(Ed)),('t',length(Tr)),('r',length(nt)),('ns',length(steps))],gates([nat(n),nat(e),nat(t),nat(r),nat(V('ns')),shape(Fo,n),C('edgescan',Ed,e,n,Z),C('triscan',Tr,t,Ed,e,n,Z),C('fshape',Fo,n,e,Z),C('forestscan',Fo,Ed,e,n,Z),C('ntscan',Ed,e,Fo,nt,r,Z,Z),C('matok',B,r,t),C('bscan',B,nt,Tr,r,t,Z,Z)],C('reduce',B,r,t,steps,V('ns'),Z,res,claim,C('rootcount',Fo,n,Z,Z)))))))
# Deterministic AST compiler. Preserve original library byte-level site strings except resolved main rename.
def compile_program():
 defs=copy.deepcopy(OLD['program']['definitions']);old=defs.pop('main')
 for s in old['sites'].values():
  if s[0]=='local':assert s[1].startswith('main.');s[1]='snfcheck.'+s[1][5:]
  assert not (s[0]=='call' and s[1]=='main')
 defs['snfcheck']=old
 def guard(x):
  while x[0]=='let':x=x[3]
  return x[0]=='caseof'
 def bridge(x):return C('bridge',x) if guard(x) else x
 for name,(ps,b) in D.items():
  assert name not in defs,name;sites={}
  def emit(x,env):
   op=x[0];sid='h'+str(len(sites));sites[sid]=None
   if op=='local':out=['local',env[x[1]]]
   elif op=='literal':out=['literal',LIT[x[1]]]
   elif op=='call':out=['call',x[1],[emit(a,env) for a in x[2]]]
   elif op=='prim':out=['prim',x[1],[emit(bridge(a),env) for a in x[2:]]]
   elif op=='get':out=['get',emit(bridge(x[1]),env),emit(bridge(x[2]),env)]
   elif op=='length':out=['length',emit(bridge(x[1]),env)]
   elif op=='let':out=['let',emit(x[2],env),emit(x[3],dict(env,**{x[1]:name+'.'+sid}))]
   elif op=='tuple':out=['tuple',[emit(a,env) for a in x[1]]]
   elif op=='case':out=['case',x[1],x[2],emit(x[3],env)]
   elif op=='caseof':
    ss=emit(x[1],env);arms=[]
    for k,(j,n,bdy) in enumerate(x[3]):arms.append([j,emit(bdy,dict(env,**{n:name+'.'+sid+'.b'+str(k)}) if n else env)])
    out=['case_of',ss,x[2],arms,None]
   else:raise ValueError(op)
   sites[sid]=out;return sid
  root=emit(b,{p:name+'.'+p for p in ps});defs[name]={'parameters':ps,'root':root,'sites':sites}
 return {'entry':'main','definitions':defs}
PROGRAM=compile_program()
POOL=dict(OLD['pool']);POOL.update({LIT[k]:k for k in range(7,12)})
def encode(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def document(obj,key,grant):
 pool=dict(POOL);cache={i:LIT[i] for i in range(12)};cache[()]='empty'
 def make(x):
  if x in cache:return cache[x]
  if type(x)==int:out=x
  elif type(x)==tuple:out=['tuple',[make(a) for a in x]]
  else:assert isinstance(x,Case);out=['case',x.ch,2 if x.ch=='zrow' else 1,x.j,make(x.p)]
  k='q'+str(len(pool));assert k not in pool;pool[k]=out;cache[x]=k;return k
 k=make(obj)
 return dict(batch='DOT0367',start=key,context=dict(admission='dot0367',admission_map='dot0367-map',build='dot-linux-reference',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='homology-F',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'input':k},offered=['input'],grant=grant,declarations=[['zrow',2],['homology',1]],program=PROGRAM,selection=['main','entry',1],builtin_pool=[])
# Exact natural tariff model of actual resolved site graph (one ordinary projection).
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x)==int else 1
def show(x):return x if type(x)==int else '⟨'+','.join(str(show(a)) for a in x)+'⟩' if type(x)==tuple else f'{x.ch}.{x.j}({show(x.p)})'
class WorkCap(Exception):pass
class Meter:
 def __init__(self,doc,cap=10**7):self.doc=doc;self.W=self.C=self.E=0;self.cap=cap;self.rows={};self.cache={}
 def pay(self,row,w,c):
  if self.W+w>self.cap:raise WorkCap((self.W,self.C,self.E,row,w,c))
  self.W+=w;self.C+=c;self.E+=1;self.rows[row]=self.rows.get(row,0)+1
 def pool(self,k):
  if k not in self.cache:
   a=self.doc['pool'][k];self.cache[k]=a if type(a)==int else tuple(self.pool(v) for v in a[1]) if a[0]=='tuple' else Case(a[1],a[3],self.pool(a[4]))
  return self.cache[k]
 def run(self):self.pay('top.entry',1,0);return self.call('main',[self.pool(self.doc['admissions']['input'])])
 def call(self,n,args):
  d=self.doc['program']['definitions'][n];env={n+'.'+p:a for p,a in zip(d['parameters'],args,strict=True)}
  if 'rules' not in d:return self.eval(n,d,d['root'],env)
  def match(p,x,b):
   if p[0]=='var':b[p[1]]=x;return True
   if not isinstance(x,Case) or (x.ch,x.j)!=(p[1],p[2]):return False
   if not p[3]:return x.p==()
   return len(p[3])==1 and match(p[3][0],x.p,b)
  for j,r in enumerate(d['rules']):
   b={}
   if all(match(p,x,b) for p,x in zip(r['patterns'],args,strict=True)):
    return self.eval(n,d,r['body'],{n+'.r'+str(j)+'.'+k:x for k,x in b.items()})
  raise RuntimeError('unmatched rule')
 def eval(self,n,d,s,env):
  a=d['sites'][s];op=a[0]
  def ev(k):return self.eval(n,d,k,env)
  if op=='literal':self.pay('literal.read',1,0);return self.pool(a[1])
  if op=='local':self.pay('local.read',1,0);return env[a[1]]
  if op=='call':xs=[ev(k) for k in a[2]];self.pay('call.ordinary',1,0);return self.call(a[1],xs)
  if op=='let':x=ev(a[1]);return self.eval(n,d,a[2],dict(env,**{n+'.'+s:x}))
  if op=='case_of':
   x=ev(a[1]);
   if isinstance(x,Case) and x.ch==a[2]:
    for j,(tag,k) in enumerate(a[3]):
     if tag==x.j:return self.eval(n,d,k,dict(env,**{n+'.'+s+'.b'+str(j):x.p}))
   return NONE if a[4] is None else ev(a[4])
  if op=='tuple':xs=tuple(ev(k) for k in a[1]);j=len(xs);self.pay('tuple.form',sum(map(h,xs))+j+1,j+1);return xs
  if op=='case':x=ev(a[3]);self.pay('case.form',h(x)+2,2);return Case(a[1],a[2],x)
  if op=='length':
   x=ev(a[1]);
   if type(x)!=tuple:self.pay('length.wrong-kind',h(x)+1,0);return NONE
   j=len(x);self.pay('length.tuple',1+bits(j),bits(j));return j
  if op=='get':
   x,y=ev(a[1]),ev(a[2]);
   if type(x)!=tuple or type(y)!=int:self.pay('get.wrong-kind',h(x)+h(y)+1,0);return NONE
   if y>=len(x):self.pay('get.outside',h(x)+h(y)+1,0);return NONE
   self.pay('get.inside',2+bits(y),0);return x[y]
  if op=='prim':
   kind=a[1];x,y=(ev(k) for k in a[2]);
   if type(x)!=int or type(y)!=int:self.pay(kind+'.wrong-kind',h(x)+h(y)+1,0);return NONE
   u,v=bits(x),bits(y);m=max(u,v);p=bits(2*(u+v+2))
   if kind=='compare':self.pay('compare.same-width' if u==v else 'compare.different-width',u+v+4+4*p+(2*m if u==v else 0),2);return Case('order',0 if x<y else 1 if x==y else 2,())
   q=x+y if kind=='add' else max(0,x-y);w=u+v+(m+1 if kind=='add' else u)+4*p+2*(m+1);self.pay(kind+'.natural',w,bits(q));return q
  raise ValueError((n,s,a))
if __name__=='__main__':(P/'PROGRAM.json').write_bytes(encode(PROGRAM))
