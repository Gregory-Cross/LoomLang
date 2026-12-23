"""Exact E3 rational congruence checker, bound 0361 signed integer library graph."""
from pathlib import Path
from dataclasses import dataclass
import sys,json,hashlib,copy
P=Path(__file__).resolve().parent
SOURCE='dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/LIBRARY.json';r=next(r for r in json.loads((P/'INPUT_BINDINGS.json').read_text())['files'] if r['path']==SOURCE);b=(P.parent/'inputs'/SOURCE).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'];OLD=json.loads(b)
@dataclass(frozen=True)
class Case:
 ch:str;j:int;p:object
NONE=Case('option',0,())
def z(x):return Case('zrow',0,x) if x>=0 else Case('zrow',1,-x-1)
def iz(x):assert isinstance(x,Case) and x.ch=='zrow' and x.j in (0,1) and type(x.p)==int and x.p>=0;return x.p if x.j==0 else -x.p-1
def pack(x):
 if type(x)==int:return x
 if isinstance(x,Case):return {'case':[x.ch,x.j,pack(x.p)]}
 if type(x) in (tuple,list):return [pack(a) for a in x]
 raise TypeError(x)
def unpack(x):
 if type(x)==int:return x
 if type(x)==dict:return Case(x['case'][0],x['case'][1],unpack(x['case'][2]))
 if type(x)==list:return tuple(map(unpack,x))
 raise TypeError(x)
def encode(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
D={};LIT={i:n for i,n in enumerate(('zero','one','two','three','four','five','six'))};LIT[()]='empty'
def V(x):return ('local',x)
def L(x):return ('literal',x)
def C(n,*a):return ('call',n,a)
def add(a,b):return ('prim','add',a,b)
def cmp(a,b):return ('prim','compare',a,b)
def get(a,b):return ('get',a,L(b) if type(b)==int else b)
def length(a):return ('length',a)
def let(n,a,b):return ('let',n,a,b)
def lets(xs,b):
 for n,a in reversed(xs):b=let(n,a,b)
 return b
def tag(ch,j,p):return ('case',ch,j,p)
def case(a,ch,*arms):return ('analysis',a,ch,arms)
Z,O,T=L(0),L(1),L(2);E=L(())
def eq(a,b,y=O,n=Z):return case(cmp(a,b),'order',(0,None,n),(1,None,y),(2,None,n))
def lt(a,b,y=O,n=Z):return case(cmp(a,b),'order',(0,None,y),(1,None,n),(2,None,n))
def le(a,b,y=O,n=Z):return case(cmp(a,b),'order',(0,None,y),(1,None,y),(2,None,n))
def gates(xs,b=O,n=Z):
 for x in reversed(xs):b=eq(x,O,b,n)
 return b
def v(*a):return tuple(map(V,a))
def inc(x):return add(x,O)
def nat(x):return C('z_isnat',x)
def shape(x,k):return eq(length(x),k)
def zg(a):return tag('zrow',0,a)
Z0=zg(Z);Z1=zg(O)
def zcmp(a,b,lo,eq_,hi):return case(C('cmp',a,b),'order',(0,None,lo),(1,None,eq_),(2,None,hi))
def zeq(a,b,y=O,n=Z):return zcmp(a,b,n,y,n)
def zpos(a):return zcmp(a,Z0,Z,Z,O)
def znonneg(a):return zcmp(a,Z0,Z,O,O)
def zmul(a,b):return C('mul',a,b)
def zadd(a,b):return C('add',a,b)
def F(n,p,b):D[n]=(p.split(),b)
A,X,n,i,j,l,h,k,Tm,W,mode,cert,x,acc,a,b,scale=v('A','X','n','i','j','l','h','k','T','w','mode','cert','x','acc','a','b','scale')
def cell(M,i,j):return get(get(M,i),j)
F('numBridge','x',x)
F('vecScan','x n i',eq(i,n,O,gates([C('z_isint',get(x,i))],C('vecScan',x,n,inc(i)))))
F('vecOK','x n',gates([shape(x,n)],C('vecScan',x,n,Z)))
F('matScan','A n i',eq(i,n,O,gates([C('vecOK',get(A,i),n)],C('matScan',A,n,inc(i)))))
F('matOK','A n',gates([shape(A,n)],C('matScan',A,n,Z)))
F('symScan','A n i j',eq(i,n,O,eq(j,n,C('symScan',A,n,inc(i),Z),gates([zeq(cell(A,i,j),cell(A,j,i))],C('symScan',A,n,i,inc(j))))))
F('triScan','T n h i j',eq(i,n,O,eq(j,n,C('triScan',Tm,n,h,inc(i),Z),gates([eq(i,j,zeq(cell(Tm,i,j),zg(h)),lt(i,j,zeq(cell(Tm,i,j),Z0),O))],C('triScan',Tm,n,h,i,inc(j))))))
F('weightScan','w n mode i',eq(i,n,O,gates([eq(mode,Z,zpos(get(W,i)),znonneg(get(W,i)))],C('weightScan',W,n,mode,inc(i)))))
# All signed values checked before arithmetic. Zero factors avoid multiplication only, not iteration.
F('term3','a b w acc',zeq(a,Z0,acc,zeq(b,Z0,acc,zeq(W,Z0,acc,zadd(acc,zmul(zmul(a,b),W))))))
F('tripleDot','T w n i j l acc',eq(l,n,acc,C('tripleDot',Tm,W,n,i,j,inc(l),C('term3',cell(Tm,i,l),cell(Tm,j,l),get(W,l),acc))))
F('matrixIdentity','A T w n scale i j',eq(i,n,O,eq(j,n,C('matrixIdentity',A,Tm,W,n,scale,inc(i),Z),gates([zeq(C('tripleDot',Tm,W,n,i,j,Z,Z0),zmul(scale,cell(A,i,j)))],C('matrixIdentity',A,Tm,W,n,scale,i,inc(j))))))
F('nonzero','x n i',eq(i,n,Z,zeq(get(x,i),Z0,C('nonzero',x,n,inc(i)),O)))
F('term2','a b acc',zeq(a,Z0,acc,zeq(b,Z0,acc,zadd(acc,zmul(a,b)))))
F('rowDot','A x n i j acc',eq(j,n,acc,C('rowDot',A,x,n,i,inc(j),C('term2',cell(A,i,j),get(x,j),acc))))
F('kernel','A x n i',eq(i,n,O,gates([zeq(C('rowDot',A,x,n,i,Z,Z0),Z0)],C('kernel',A,x,n,inc(i)))))
F('quadratic','A x n i acc',eq(i,n,acc,C('quadratic',A,x,n,inc(i),C('term2',get(x,i),C('rowDot',A,x,n,i,Z,Z0),acc))))
def out(i):return tag('form',i,E)
F('pointProof','A x n',gates([C('vecOK',x,n),C('nonzero',x,n,Z)],zcmp(C('quadratic',A,x,n,Z,Z0),Z0,out(2),Z,Z)))
F('positiveProof','A n mode cert',gates([shape(cert,L(5))],lets([('h',get(cert,0)),('k',get(cert,1)),('T',get(cert,2)),('w',get(cert,3)),('x',get(cert,4))],gates([lt(Z,h),lt(Z,k),C('matOK',Tm,n),C('vecOK',W,n),C('triScan',Tm,n,h,Z,Z),C('weightScan',W,n,mode,Z),C('matrixIdentity',A,Tm,W,n,zmul(zmul(zg(h),zg(h)),zg(k)),Z,Z)],eq(mode,Z,gates([shape(x,Z)],out(0)),gates([C('vecOK',x,n),C('nonzero',x,n,Z),C('kernel',A,x,n,Z)],out(1)))))))
inp=V('input');F('checkForm','input',gates([shape(inp,L(4))],lets([('n',get(inp,0)),('A',get(inp,1)),('mode',get(inp,2)),('cert',get(inp,3))],gates([nat(n),le(mode,T),C('matOK',A,n),C('symScan',A,n,Z,Z)],eq(mode,T,C('pointProof',A,cert,n),C('positiveProof',A,n,mode,cert))))))
# Copy exact public 0361 signed function closure with guarded helper calls unchanged.
def compile_program():
 old=OLD['program']['definitions'];needed=set()
 def dep(k):
  if k in needed:return
  needed.add(k)
  for a in old[k]['sites'].values():
   if a[0]=='call':dep(a[1])
 for k in ('z_isnat','z_isint','cmp','mul','add'):dep(k)
 defs={k:copy.deepcopy(old[k]) for k in sorted(needed)}
 def bridge(x):
  y=x
  while y[0]=='let':y=y[3]
  return C('numBridge',x) if y[0]=='analysis' else x
 for name,(ps,body) in D.items():
  assert name not in defs;sites={}
  def emit(x,env):
   op=x[0];sid='q'+str(len(sites));sites[sid]=None
   if op=='local':out=['local',env[x[1]]]
   elif op=='literal':out=['literal',LIT[x[1]]]
   elif op=='call':out=['call',x[1],[emit(a,env) for a in x[2]]]
   elif op=='prim':out=['prim',x[1],[emit(bridge(a),env) for a in x[2:]]]
   elif op=='get':out=['get',emit(bridge(x[1]),env),emit(bridge(x[2]),env)]
   elif op=='length':out=['length',emit(bridge(x[1]),env)]
   elif op=='let':out=['let',emit(x[2],env),emit(x[3],dict(env,**{x[1]:name+'.'+sid}))]
   elif op=='case':out=['case',x[1],x[2],emit(x[3],env)]
   elif op=='analysis':out=['case_of',emit(x[1],env),x[2],[[j,emit(b,dict(env,**{a:name+'.'+sid+'.b'+str(k)}) if a else env)] for k,(j,a,b) in enumerate(x[3])],None]
   else:raise ValueError(op)
   sites[sid]=out;return sid
  root=emit(body,{p:name+'.'+p for p in ps});defs[name]={'parameters':ps,'sites':sites,'root':root}
 return {'entry':'checkForm','definitions':defs},needed
PROGRAM,LIB_CLOSURE=compile_program()
POOL=dict(OLD['pool']);DECL={'zrow':2,'form':3}
def document(obj,key,grant):
 pool=dict(POOL);cache={i:LIT[i] for i in range(7)};cache[()]='empty'
 def make(x):
  if x in cache:return cache[x]
  if type(x)==int:assert x>=0;out=x
  elif type(x)==tuple:out=['tuple',[make(v) for v in x]]
  else:assert isinstance(x,Case);out=['case',x.ch,DECL.get(x.ch,2),x.j,make(x.p)]
  name='a'+str(len(pool));assert name not in pool;pool[name]=out;cache[x]=name;return name
 k=make(obj);return dict(batch='DOT0376',start=key,context=dict(admission='dot0376',admission_map='dot0376-map',build='dot-linux-reference',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='quadratic-form-F',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'input':k},offered=['input'],grant=grant,declarations=[['zrow',2],['form',3]],program=PROGRAM,selection=['checkForm','entry',1],builtin_pool=[])
def bits(x):return max(1,x.bit_length())
def hval(x):return bits(x) if type(x)==int else 1
def show(x):return x if type(x)==int else '⟨'+','.join(str(show(a)) for a in x)+'⟩' if type(x)==tuple else f'{x.ch}.{x.j}({show(x.p)})'
class WorkCap(Exception):pass
@dataclass(frozen=True)
class Tail:
 d:str;a:tuple
class Meter:
 """Full-funded exact E3 site meter; tail calls trampoline, ruled heads structural."""
 def __init__(self,doc,cap=10**7):self.doc=doc;self.W=self.C=self.E=0;self.cap=cap;self.rows={};self.cache={}
 def pay(self,row,w,c):
  if self.W+w>self.cap:raise WorkCap((self.W,self.C,self.E,row,w,c))
  self.W+=w;self.C+=c;self.E+=1;self.rows[row]=self.rows.get(row,0)+1
 def pool(self,k):
  if k not in self.cache:
   x=self.doc['pool'][k];self.cache[k]=x if type(x)==int else tuple(self.pool(a) for a in x[1]) if x[0]=='tuple' else Case(x[1],x[3],self.pool(x[4]))
  return self.cache[k]
 def run(self):self.pay('top.entry',1,0);return self.call(self.doc['program']['entry'],(self.pool(self.doc['admissions']['input']),))
 def call(self,n,args):
  while True:
   d=self.doc['program']['definitions'][n]
   if 'rules' not in d:env={n+'.'+p:a for p,a in zip(d['parameters'],args,strict=True)};root=d['root']
   else:
    def match(p,x,b):
     if p[0]=='var':b[p[1]]=x;return True
     if not isinstance(x,Case) or (x.ch,x.j)!=(p[1],p[2]):return False
     if not p[3]:return x.p==()
     return len(p[3])==1 and match(p[3][0],x.p,b)
    for j,r in enumerate(d['rules']):
     b={}
     if all(match(p,x,b) for p,x in zip(r['patterns'],args,strict=True)):env={n+'.r'+str(j)+'.'+k:a for k,a in b.items()};root=r['body'];break
    else:raise RuntimeError('unmatched rule')
   out=self.eval(n,d,root,env,True)
   if not isinstance(out,Tail):return out
   n,args=out.d,out.a
 def eval(self,n,d,s,env,tail=False):
  a=d['sites'][s];op=a[0]
  def ev(k):return self.eval(n,d,k,env)
  if op=='literal':self.pay('literal.read',1,0);return self.pool(a[1])
  if op=='local':self.pay('local.read',1,0);return env[a[1]]
  if op=='call':xs=tuple(ev(k) for k in a[2]);self.pay('call.ordinary',1,0);return Tail(a[1],xs) if tail else self.call(a[1],xs)
  if op=='let':x=ev(a[1]);return self.eval(n,d,a[2],dict(env,**{n+'.'+s:x}),tail)
  if op=='case_of':
   x=ev(a[1]);
   if isinstance(x,Case) and x.ch==a[2]:
    for j,(k,b) in enumerate(a[3]):
     if k==x.j:return self.eval(n,d,b,dict(env,**{n+'.'+s+'.b'+str(j):x.p}),tail)
   return NONE if a[4] is None else self.eval(n,d,a[4],env,tail)
  if op=='tuple':xs=tuple(ev(k) for k in a[1]);j=len(xs);self.pay('tuple.form',sum(map(hval,xs))+j+1,j+1);return xs
  if op=='case':x=ev(a[3]);self.pay('case.form',hval(x)+2,2);return Case(a[1],a[2],x)
  if op=='length':
   x=ev(a[1]);
   if type(x)!=tuple:self.pay('length.wrong-kind',hval(x)+1,0);return NONE
   j=len(x);self.pay('length.tuple',1+bits(j),bits(j));return j
  if op=='get':
   x,y=ev(a[1]),ev(a[2]);
   if type(x)!=tuple or type(y)!=int:self.pay('get.wrong-kind',hval(x)+hval(y)+1,0);return NONE
   if y>=len(x):self.pay('get.outside',hval(x)+hval(y)+1,0);return NONE
   self.pay('get.inside',2+bits(y),0);return x[y]
  if op=='prim':
   kind=a[1];x,y=(ev(k) for k in a[2]);
   if type(x)!=int or type(y)!=int:self.pay(kind+'.wrong-kind',hval(x)+hval(y)+1,0);return NONE
   u,v=bits(x),bits(y);m=max(u,v);p=bits(2*(u+v+2))
   if kind=='compare':self.pay('compare.same-width' if u==v else 'compare.different-width',u+v+4+4*p+(2*m if u==v else 0),2);return Case('order',0 if x<y else 1 if x==y else 2,())
   q=x+y if kind=='add' else max(0,x-y);self.pay(kind+'.natural',u+v+(m+1 if kind=='add' else u)+4*p+2*(m+1),bits(q));return q
  raise ValueError((n,s,a))
def audit():
 counts={'order':3,'zrow':2,'option':2,'truth':2,'form':3};assert all(OLD['program']['definitions'][k]==PROGRAM['definitions'][k] for k in LIB_CLOSURE)
 for n,d in PROGRAM['definitions'].items():
  ss=d['sites']
  for k,a in ss.items():
   if a[0]=='case_of' and a[4] is None:assert len(a[3])==counts[a[2]],(n,k)
   if a[0] in ('prim','get','length'):
    for op in a[2] if a[0]=='prim' else a[1:]:
     while ss[op][0]=='let':op=ss[op][2]
     assert ss[op][0]!='case_of',(n,k,op)
if __name__=='__main__':audit();(P/'PROGRAM.json').write_bytes(encode(PROGRAM));print('defs',len(PROGRAM['definitions']),'bound unchanged',len(LIB_CLOSURE))
