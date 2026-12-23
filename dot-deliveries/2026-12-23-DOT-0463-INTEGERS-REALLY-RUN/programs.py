"""Resolved a4-pair generators, named choice vs sign-and-size tuple.
All IDs generated afresh; no source parser. Signed-zero policy is a proposal."""
import json, itertools, random
def V(v):return ('v',v)
def L(v):return ('l',v)
def C(f,*a):return ('call',f,a)
def T(*a):return ('tuple',a)
def P(f,*a):return ('prim',f,a)
def G(t,n):return ('get',t,L(n))
def K(tag,a):return ('case','Integer',tag,a)
def Let(v,a,b):return ('let',v,a,b)
def Case(x,ch,*branches):return ('analysis',x,ch,branches)
def choose(a,b,lt,eq,gt):return Case(P('compare',a,b),'order',('_l',lt),('_e',eq),('_g',gt))
def eq(a,b,y,n):return choose(a,b,n,y,n)
def A(a,b):return P('add',a,b)
def S(a,b):return P('sub',a,b)
def M(a,b):return P('mul',a,b)
def D(a,b):return P('divmod',a,b)
X,Y,a,b,s,t,m,u,v,z,B,g=map(V,['x','y','a','b','s','t','m','u','v','z','B','g'])
OPS=('abs','neg','compare','add','sub','mul','qr','gcd','frompair')
class Prog:
 def __init__(self,mode):
  self.mode=mode;self.defs={};self.pool={};self.values={}
 def val(self,val):
  if isinstance(val,int):k=('nat',val); entry=val
  elif val[0]=='case':
   k=tuple(val);entry=['case',val[1],2,val[2],self.val(val[3])]
  else:
   children=tuple(self.val(x)for x in val);k=('tuple',children);entry=['tuple',list(children)]
  if k not in self.values:
   r='p'+str(len(self.values));self.pool[r]=entry;self.values[k]=r
  return self.values[k]
 def d(self,name,args,tree):
  nodes={};i=itertools.count()
  def rec(e,env):
   id='s'+str(next(i));typ,*p=e
   if typ=='v': n=['local',name+'.'+env[p[0]]]
   elif typ=='l': n=['literal',self.val(p[0])]
   elif typ in ('call','prim'): n=[typ,p[0],[rec(x,env)for x in p[1]]]
   elif typ=='get':n=['get',rec(p[0],env),rec(p[1],env)]
   elif typ=='tuple':n=['tuple',[rec(x,env)for x in p[0]]]
   elif typ=='case':n=['case',p[0],p[1],rec(p[2],env)]
   elif typ=='let':n=['let',rec(p[1],env),rec(p[2],{**env,p[0]:id})]
   elif typ=='analysis':n=['case_of',rec(p[0],env),p[1],[[j,rec(body,{**env,var:id+'.b'+str(j)})]for j,(var,body)in enumerate(p[2])],None]
   else:raise ValueError(e)
   nodes[id]=n;return id
  ps=args.split();root=rec(tree,{x:x for x in ps})
  self.defs[name]={'parameters':ps,'root':root,'sites':nodes}
 def number(self,n):
  if self.mode=='rows':return ('case','Integer',int(n<0),n if n>=0 else -n-1)
  return (int(n<0),abs(n))
 def doc(self,value,label,grant=None):
  r=self.val(value)
  return dict(batch='I463',start=label,builtin_pool=[],context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),declarations={'Integer':2}if self.mode=='rows'else {},grant=grant or dict(W=10**9,C=10**8),admissions={'h':r},offered=['h'],pool=self.pool,program={'entry':'entrypoint','definitions':self.defs},selection=['entrypoint','s0',1])
def lib(mode):
 p=Prog(mode);d=p.d
 rows=mode=='rows';zero=L(0);one=L(1)
 pos=lambda n:K(0,n)if rows else T(zero,n)
 neg=lambda n:K(1,n)if rows else T(one,n)
 # Flatten each pair of signs with a case analysis or tuple fields. Each payload from an analysis is used via a local.
 if rows:
  def unpack(x,var,pp,nn):return Case(x,'Integer',(var,pp),(var,nn))
 else:
  def unpack(x,var,pp,nn):return Let(var,G(x,1),eq(G(x,0),zero,pp,nn))
 d('abs','x',unpack(X,'a',a,A(a,one)if rows else a))
 d('negative','x',unpack(X,'a',zero,one))
 d('signed','s m',eq(m,zero,pos(zero),eq(s,zero,pos(m),neg(S(m,one)if rows else m))))
 d('neg','x',unpack(X,'a',C('signed',one,a),pos(A(a,one)if rows else a)))
 d('frompair','a b',choose(a,b,neg(S(S(b,a),one)if rows else S(b,a)),pos(zero),pos(S(a,b))))
 # Compare returns natural tag to avoid reusing order payload contribution.
 cmp=lambda x,y:choose(x,y,zero,one,L(2))
 d('compare','x y',unpack(X,'a',unpack(Y,'b',cmp(a,b),L(2)),unpack(Y,'b',zero,cmp(b,a))))
 d('add','x y',unpack(X,'a',unpack(Y,'b',pos(A(a,b)),C('frompair',a,A(b,one)if rows else b)),unpack(Y,'b',C('frompair',b,A(a,one)if rows else a),neg(A(A(a,b),one)if rows else A(a,b)))))
 d('sub','x y',C('add',X,C('neg',Y)))
 d('mul','x y',C('signed',P('xor',C('negative',X),C('negative',Y)),M(C('abs',X),C('abs',Y))))
 ordinary=T(C('signed',s,u),pos(v))
 correction=T(C('signed',s,A(u,one)),pos(S(B,v)))
 qr=eq(C('negative',X),zero,ordinary,eq(v,zero,ordinary,correction))
 for name,expr in [('s',P('xor',C('negative',X),C('negative',Y))),('v',G(z,1)),('u',G(z,0)),('z',D(C('abs',X),B))]:
  qr=Let(name,expr,qr)
 d('qr','x y',Let('B',C('abs',Y),eq(B,zero,T(pos(zero),X),qr)))
 d('g','a b',eq(b,zero,a,C('g',b,G(D(a,b),1))))
 factors=T(pos(g),C('signed',C('negative',X),G(D(a,g),0)),C('signed',C('negative',Y),G(D(b,g),0)))
 d('gcd','x y',Let('a',C('abs',X),Let('b',C('abs',Y),Let('g',C('g',a,b),eq(g,zero,T(pos(zero),pos(zero),pos(zero)),factors)))))
 return p
def start(mode,a,b,op=None,label=None):
 p=lib(mode);raw=V('p')
 x,y=G(raw,0),G(raw,1)
 def expr(name):
  if name=='frompair':return C(name,C('abs',x),C('abs',y))
  return C(name,x)if name in ('abs','neg')else C(name,x,y)
 p.d('entrypoint','p',expr(op)if op else T(*(expr(name)for name in OPS)))
 return p.doc(tuple(map(p.number,(a,b))),label or f'{mode}-{a}-{b}-{op or "all"}')
def panel():
 rng=random.Random(463)
 for i in range(2000):
  if i%4: yield 'draw'+str(i),rng.randint(-128,128),rng.randint(-128,128)
  else:
   x,y=(2**rng.randint(0,32)+rng.randint(-1,1)for _ in range(2))
   yield 'draw'+str(i), x*rng.choice((-1,1)),y*rng.choice((-1,1))
 for a in range(-8,9):
  for b in range(-8,9):yield f'grid{a}_{b}',a,b
if __name__=='__main__':
 print(json.dumps(start('rows',-17,6),separators=(',',':')))
