"""E3 Pell verifier generator; all evaluator-side arithmetic is written E3.
AST, descending ladder multiply and guard idioms adapted from bound 0332.
Python arithmetic generates fixtures/model only, not the verifier graph.
"""
from dataclasses import dataclass
from collections import Counter
from pathlib import Path
import json,sys
V=lambda x:('v',x)
L=lambda x:('l',x)
C=lambda d,*xs:('call',d,xs)
T=lambda *xs:('tuple',xs)
K=lambda ch,j,x:('case',ch,j,x)
A=lambda x,y:('prim','add',x,y)
S=lambda x,y:('prim','sub',x,y)
CMP=lambda x,y:('prim','compare',x,y)
G=lambda x,i:('get',x,L(i) if type(i)==int else i)
LEN=lambda x:('length',x)
B=lambda x,a,b:('let',x,a,b)
Q=lambda a,b,l,e,g:('caseof',CMP(a,b),'order',[(0,None,l),(1,None,e),(2,None,g)])
Z=L(0); I=L(1); E=L('empty')
BAD=K('truth',0,E)
def eq(a,b,y,n=BAD):return Q(a,b,n,y,n)
def gt(a,b,y,n=BAD):return Q(a,b,n,n,y)
def lt(a,b,y,n=BAD):return Q(a,b,y,n,n)
def le(a,b,y,n=BAD):return Q(a,b,y,y,n)
def ne(a,b,y,n=BAD):return Q(a,b,y,n,y)
def yes(j):return K('pell',j,E)
def gates(tests,body):
 for test in reversed(tests): body=test(body)
 return body
def lets(binds,body):
 for k,v in reversed(binds):body=B(k,v,body)
 return body
D={};R={}
def F(d,ps,body):D[d]=(ps.split(),body)
def nats(*xs):
 return [lambda body,x=x:eq(C('isnat',x),I,body) for x in xs]
def shape(x,n,body):return eq(C('eqtag',CMP(LEN(x),L(n))),I,body)
R['orderNat']=(['x'],[([['con','order',j,[]]],I,[]) for j in (1,2)]+[([['var','x']],Z,['x'])])
R['eqtag']=(['x'],[([['con','order',1,[]]],I,[]),([['var','x']],Z,['x'])])
F('isnat','x',C('orderNat',CMP(V('x'),Z)))
# Verified descending power ladder: returns (weighted quotient, remainder).
n,s,w=map(V,('n','s','w'))
F('ladder','n s w',gt(s,n,T(Z,n),B('t',C('ladder',n,A(s,s),A(w,w)),B('r',G(V('t'),1),gt(s,V('r'),V('t'),T(A(G(V('t'),0),w),S(V('r'),s)))))))
a,b=map(V,('a','b'))
F('mul','a b',eq(a,Z,Z,eq(b,Z,Z,lt(a,b,G(C('ladder',a,I,b),0),G(C('ladder',b,I,a),0)))))
M=lambda a,b:C('mul',a,b)
# End proof: even L yields +1 directly; odd L first yields -1, square for +1.
x,y,p,q,odd,mode=map(V,('x','y','p','q','odd','mode'))
F('pair','x y p q mode',eq(x,p,eq(y,q,eq(mode,Z,yes(0),yes(1)))))
F('finish','x y p q odd mode',
  eq(mode,L(2),eq(odd,Z,eq(x,Z,eq(y,Z,yes(2)))),
    eq(mode,I,eq(odd,I,C('pair',x,y,p,q,mode)),
      eq(mode,Z,eq(odd,Z,C('pair',x,y,p,q,mode),
        C('pair',x,y,A(A(M(p,p),M(p,p)),I),A(M(p,q),M(p,q)),mode))))))
# Loop variables: a0,d and prior complete quotient, previous two convergents.
d,a0,per,n,i,mp,dp,ap,p2,p1,q2,q1,odd,mode,x,y=map(V,('d','a0','per','n','i','mp','dp','ap','p2','p1','q2','q1','odd','mode','x','y'))
m,r,a=map(V,('m','r','a'))
pp,qq,oo=map(V,('pp','qq','oo'))
advance=lets([('pp',A(M(ap,p1),p2)),('qq',A(M(ap,q1),q2)),('oo',S(I,odd))],
 eq(A(i,I),n,eq(m,a0,eq(r,I,eq(a,A(a0,a0),C('finish',x,y,pp,qq,oo,mode)))),
   gt(r,I,C('loop',d,a0,per,n,A(i,I),m,r,a,p1,pp,q1,qq,oo,mode,x,y))))
# exact period recurrence/floor; intermediate products computed over naturals
valid=gates(nats(m,r,a),
  gates([lambda t:le(m,a0,t),lambda t:gt(r,Z,t),lambda t:gt(a,Z,t),
         lambda t:eq(A(m,mp),M(ap,dp),t),
         lambda t:eq(d,A(M(m,m),M(dp,r)),t),
         lambda t:le(M(a,r),A(a0,m),t),
         lambda t:lt(A(a0,m),M(A(a,I),r),t)],advance))
row=shape(V('row'),3,lets([('m',G(V('row'),0)),('r',G(V('row'),1)),('a',G(V('row'),2))],valid))
F('loop','d a0 per n i mp dp ap p2 p1 q2 q1 odd mode x y',B('row',G(per,i),row))
root=gates(nats(d,x,y,mode,a0),gates([lambda t:le(mode,L(2),t),lambda t:gt(a0,Z,t),
 lambda t:lt(M(a0,a0),d,t), lambda t:lt(d,M(A(a0,I),A(a0,I)),t)],
 B('n',LEN(per),eq(C('isnat',n),I,gt(n,Z,C('loop',d,a0,per,n,Z,Z,I,a0,Z,I,I,Z,Z,mode,x,y))))))
F('main','arg',shape(V('arg'),6,lets([(name,G(V('arg'),k)) for k,name in enumerate(('d','x','y','mode','a0','per'))],root)))
def compile_program():
 labels={0:'zero',1:'one',2:'two',3:'three',4:'four',5:'five',6:'six','empty':'empty'}
 pool={v:k if type(k)==int else ['tuple',[]] for k,v in labels.items()}
 pr={'entry':'main','definitions':{}}
 for dn,(ps,body) in {**D,**{k:(ps,None) for k,(ps,_) in R.items()}}.items():
  sites={}
  def emit(e,scope):
   s='s'+str(len(sites));sites[s]=None;op,*a=e
   def ee(c):return emit(c,scope)
   if op=='v':node=['local',scope[a[0]]]
   elif op=='l':node=['literal',labels[a[0]]]
   elif op=='call':node=['call',a[0],[ee(x) for x in a[1]]]
   elif op=='tuple':node=['tuple',[ee(x) for x in a[0]]]
   elif op=='case':node=['case',a[0],a[1],ee(a[2])]
   elif op=='prim':node=['prim',a[0],[ee(a[1]),ee(a[2])]]
   elif op=='get':node=['get',ee(a[0]),ee(a[1])]
   elif op=='length':node=['length',ee(a[0])]
   elif op=='let':node=['let',ee(a[1]),emit(a[2],{**scope,a[0]:dn+'.'+s})]
   elif op=='caseof':
    sub=ee(a[0]);arms=[]
    for j,(i,b,bb) in enumerate(a[2]):
     inner={**scope,**({b:dn+'.'+s+'.b'+str(j)} if b else {})};arms.append([i,emit(bb,inner)])
    node=['case_of',sub,a[1],arms,None]
   else:raise ValueError(op)
   sites[s]=node;return s
  if body is not None:
   root=emit(body,{p:dn+'.'+p for p in ps})
   pr['definitions'][dn]={'parameters':ps,'root':root,'sites':sites}
  else:
   rr=[]
   for i,(pat,bb,vs) in enumerate(R[dn][1]):
    rr.append({'patterns':pat,'body':emit(bb,{v:dn+'.r'+str(i)+'.'+v for v in vs})})
   pr['definitions'][dn]={'parameters':ps,'rules':rr,'sites':sites}
 return {'program':pr,'declarations':[['pell',3]],'pool':pool,'builtin_pool':[]}
@dataclass(frozen=True)
class Case:
 ch:str
 j:int
 v:object
NONE=Case('option',0,())
def show(v):
 if type(v)==int:return str(v)
 if isinstance(v,Case):return f'{v.ch}.{v.j}('+show(v.v)+')'
 assert type(v)==tuple
 return '⟨'+','.join(map(show,v))+'⟩'
def pack(v):
 if type(v)==int:return v
 if isinstance(v,Case):return {'case':[v.ch,v.j,pack(v.v)]}
 assert type(v)==tuple;return [pack(a) for a in v]
def unpack(v):
 if type(v)==int:return v
 if type(v)==dict:
  x=v['case'];return Case(x[0],x[1],unpack(x[2]))
 assert type(v)==list;return tuple(map(unpack,v))
def bits(v):return max(1,v.bit_length())
def h(v):return bits(v) if type(v)==int else 1
def encode(v):return (json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def start(doc,v,W,C,key):
 pool=doc['pool'].copy();by={v:k for k,v in pool.items() if type(v)==int};by[()]='empty'
 counts={'pell':3,'option':2,'truth':2,'order':3}
 def valid(v):
  if type(v)==int:assert v>=0
  elif isinstance(v,Case):assert v.ch in counts and type(v.j)==int and 0<=v.j<counts[v.ch];valid(v.v)
  else:assert type(v)==tuple;[valid(c) for c in v]
 valid(v)
 def install(v):
  if v in by:return by[v]
  if type(v)==int:val=v
  elif isinstance(v,Case):val=['case',v.ch,counts[v.ch],v.j,install(v.v)]
  else:val=['tuple',[install(c) for c in v]]
  k='p'+str(len(pool));by[v]=k;pool[k]=val;return k
 label=install(v)
 return {'batch':'DOT0353','start':key,'context':{'admission':'dot0353','admission_map':'dot0353-map','build':'dot-linux-reference','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'pell-certificate','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':W,'C':C},'declarations':doc['declarations'],'program':doc['program'],'selection':['main','entry',1],'builtin_pool':doc['builtin_pool']}
class OverWork(Exception):pass
class Meter:
 """Exact successful event tariff model; not physical or installed run."""
 def __init__(self,doc,cap=None):self.doc=doc;self.cap=cap;self.W=self.C=self.E=0;self.rows=Counter()
 def pay(self,row,w,c):
  if self.cap is not None and self.W+w>self.cap:raise OverWork((self.W,self.C,self.E,w,c,row))
  self.W+=w;self.C+=c;self.E+=1;self.rows[row]+=1
 def run(self,v):
  self.pay('top.entry',1,0);return self.call('main',[v])
 def call(self,d,xs):
  while True:
   f=self.doc['program']['definitions'][d]
   if 'root' in f:
    v=self.eval(d,f['root'],dict(zip((d+'.'+p for p in f['parameters']),xs,strict=True)),True)
   else:
    for i,r in enumerate(f['rules']):
     env={}
     def mat(p,v):
      if p[0]=='var':env[d+'.r'+str(i)+'.'+p[1]]=v;return True
      return isinstance(v,Case) and v.ch==p[1] and v.j==p[2] and (v.v==() if not p[3] else mat(p[3][0],v.v))
     if all(mat(p,v) for p,v in zip(r['patterns'],xs,strict=True)):
      v=self.eval(d,r['body'],env,True);break
    else:raise AssertionError('rule unmatched')
   if isinstance(v,Jump):d,xs=v.d,v.xs
   else:return v
 def eval(self,d,s,env,tail=False):
  op,*a=self.doc['program']['definitions'][d]['sites'][s]
  def ee(c):return self.eval(d,c,env)
  if op=='local':self.pay('local.read',1,0);return env[a[0]]
  if op=='literal':
   self.pay('literal.read',1,0);v=self.doc['pool'][a[0]];return () if v==['tuple',[]] else v
  if op=='let':return self.eval(d,a[1],{**env,d+'.'+s:ee(a[0])},tail)
  if op=='call':
   xs=[ee(c) for c in a[1]];self.pay('call.ordinary',1,0)
   return Jump(a[0],xs) if tail and a[0]==d else self.call(a[0],xs)
  if op=='tuple':
   v=tuple(ee(c) for c in a[0]);j=len(v);self.pay('tuple.form',sum(map(h,v))+j+1,j+1);return v
  if op=='case':
   v=ee(a[2]);self.pay('case.form',h(v)+2,2);return Case(a[0],a[1],v)
  if op=='case_of':
   v=ee(a[0])
   if not isinstance(v,Case) or v.ch!=a[1]:return NONE
   for i,(j,c) in enumerate(a[2]):
    if j==v.j:return self.eval(d,c,{**env,d+'.'+s+'.b'+str(i):v.v},tail)
   return NONE if a[3] is None else self.eval(d,a[3],env,tail)
  if op=='length':
   v=ee(a[0])
   if type(v)!=tuple:self.pay('length.wrong-kind',h(v)+1,0);return NONE
   j=len(v);self.pay('length.tuple',1+bits(j),bits(j));return j
  if op=='get':
   v,i=ee(a[0]),ee(a[1])
   if type(v)==tuple and type(i)==int and i<len(v):self.pay('get.inside',2+bits(i),0);return v[i]
   self.pay('get.outside' if type(v)==tuple and type(i)==int else 'get.wrong-kind',h(v)+h(i)+1,0);return NONE
  if op=='prim':
   x,y=(ee(c) for c in a[1]);kind=a[0]
   if type(x)!=int or type(y)!=int:self.pay(kind+'.wrong-kind',h(x)+h(y)+1,0);return NONE
   w,b=bits(x),bits(y);m=max(w,b);p=bits(2*(w+b+2))
   if kind=='add':
    v=x+y;self.pay('add.natural',w+b+3*(m+1)+4*p,bits(v));return v
   if kind=='sub':
    v=max(x-y,0);self.pay('sub.natural',w+b+w+4*p+2*(m+1),bits(v));return v
   assert kind=='compare'
   self.pay('compare.same-width' if w==b else 'compare.different-width',w+b+4+4*p+(2*m if w==b else 0),2);return Case('order',0 if x<y else 2 if x>y else 1,())
  raise ValueError(op)
@dataclass
class Jump:
 d:str
 xs:list
if __name__=='__main__':
 Path(__file__).with_name('PROGRAM.json').write_bytes(encode(compile_program()))
