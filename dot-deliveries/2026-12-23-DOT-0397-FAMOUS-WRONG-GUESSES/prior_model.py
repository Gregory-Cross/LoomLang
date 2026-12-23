"""Pratt educational checker: compile a closed, finite written E3/E4 graph and price model."""
from dataclasses import dataclass
from collections import Counter
import json
@dataclass(frozen=True)
class Case:
    ch:str;j:int;v:object
T=Case('truth',1,());F=Case('truth',0,());NONE=Case('option',0,())
PRIME=Case('prime',0,());COMP=Case('composite',0,());UNK=Case('unknown',0,())
def V(x):return ('v',x)
def L(x):return ('l',x)
def C(n,*xs):return ('call',n,xs)
def Tu(*xs):return ('tuple',xs)
def P(op,x,y):return ('prim',op,x,y)
def A(x,y):return P('add',x,y)
def S(x,y):return P('sub',x,y)
def G(x,i):return ('get',x,L(i) if type(i)==int else i)
def Len(x):return ('length',x)
def B(x,t,b):return ('let',x,t,b)
def Q(x,y,l,e,g):return ('caseof',P('compare',x,y),'order',[(0,None,l),(1,None,e),(2,None,g)])
def eq(x,y):return Q(x,y,L('false'),L('true'),L('false'))
def ne(x,y):return Q(x,y,L('true'),L('false'),L('true'))
def lt(x,y):return Q(x,y,L('true'),L('false'),L('false'))
def gt(x,y):return Q(x,y,L('false'),L('false'),L('true'))
def le(x,y):return Q(x,y,L('true'),L('true'),L('false'))
def iff(x,y,no=L('false')):return ('caseof',x,'truth',[(0,None,no),(1,None,y)])
def guard(tests,body):
 for test in reversed(tests):body=iff(test,body)
 return body
Z,I,D=L(0),L(1),L(2)
def nat(x):return Q(x,Z,L('false'),L('true'),L('true'))
def fields(x,k,body):
 for i,name in reversed(list(enumerate(k))):body=B(name,G(x,i),body)
 return body
def defs_for(edition,slow=False):
 f={}
 def F(n,ps,b):f[n]=(ps.split(),b)
 x,y,p,n,r,a,b,g,e,limit,acc,q,k,t,i,prev,fs,cert,child=map(V,'x y p n r a b g e lim acc q k t i prev fs cert child'.split())
 F('addmod','a b n',B('r',A(a,b),Q(r,n,r,Z,S(r,n))))
 if edition==3:
  # Binary product ladder. At level p, x is the multiplicand times p, exact.
  F('mulstep','x y p',B('d',A(p,p),iff(gt(V('d'),y),Tu(S(y,p),x),
    B('t',C('mulstep',A(x,x),y,V('d')),B('r',G(t,0),iff(lt(r,p),t,Tu(S(r,p),A(G(t,1),x))))))))
  F('mul','a b',iff(eq(a,Z),Z,iff(eq(b,Z),Z,iff(eq(a,I),b,iff(eq(b,I),a,
    Q(a,b,G(C('mulstep',b,a,I),1),G(C('mulstep',a,b,I),1),G(C('mulstep',a,b,I),1)))))))
  # Product modulo n: x and accumulated value always <n. No division or multiplication primitive.
  F('mmstep','x y p n',B('d',A(p,p),iff(gt(V('d'),y),Tu(S(y,p),x),
    B('t',C('mmstep',C('addmod',x,x,n),y,V('d'),n),B('r',G(t,0),iff(lt(r,p),t,Tu(S(r,p),C('addmod',G(t,1),x,n))))))))
  F('mmul','a b n',iff(eq(a,Z),Z,iff(eq(b,Z),Z,iff(eq(a,I),b,iff(eq(b,I),a,
    Q(a,b,G(C('mmstep',b,a,I,n),1),G(C('mmstep',a,b,I,n),1),G(C('mmstep',a,b,I,n),1)))))))
 else:
  F('mul','a b',P('mul',a,b))
  F('mmul','a b n',G(P('divmod',P('mul',a,b),n),1))
 # Base g is already a residue; exponent nonnegative, modulus >=2.
 if slow:
  F('pow','g e n',iff(eq(e,Z),I,C('mmul',g,C('pow',g,S(e,I),n),n)))
 else:
  F('powstep','g e p n',B('d',A(p,p),iff(gt(V('d'),e),Tu(S(e,p),g),
    B('t',C('powstep',C('mmul',g,g,n),e,V('d'),n),B('r',G(t,0),iff(lt(r,p),t,Tu(S(r,p),C('mmul',G(t,1),g,n))))))))
  F('pow','g e n',iff(eq(e,Z),I,iff(eq(e,I),g,iff(eq(e,D),C('mmul',g,g,n),G(C('powstep',g,e,I,n),1)))))
 # Multiply q into accumulator k times. Return 0 on overshoot (positive accumulator otherwise).
 F('prod','lim acc q k',iff(eq(k,Z),acc,
   B('r',C('mul',acc,q),iff(gt(r,limit),Z,C('prod',limit,r,q,S(k,I)))) ))
 # Each row exactly 4 fields, typed, bounds validated before arithmetic/recursive cert.
 row=V('row')
 validations=[nat(q),nat(k),nat(t),gt(q,prev),lt(q,n),gt(k,Z),le(k,limit),gt(t,Z),le(t,limit)]
 rowbody=guard(validations,guard([eq(C('mul',q,t),limit),C('prime',q,child),ne(C('pow',g,t,n),I)],
       B('next',C('prod',limit,acc,q,k),iff(gt(V('next'),Z),
              C('rows',n,limit,g,fs,A(i,I),q,V('next'),V('len'))))))
 F('rows','n lim g fs i prev acc len',
   Q(i,V('len'),B('row',G(fs,i),iff(eq(Len(row),L(4)),fields(row,['q','k','t','child'],rowbody))),eq(acc,limit),L('false')))
 # pcert base and step. Each recursive call has previously validated q<p.
 step=V('step')
 stepbody=guard([nat(g),gt(g,I),lt(g,n)],B('len',Len(fs),guard([nat(V('len')),gt(V('len'),Z)],
   B('lim',S(n,I),guard([C('rows',n,limit,g,fs,Z,I,I,V('len'))],eq(C('pow',g,limit,n),I))))))
 F('prime','n cert',guard([nat(n),gt(n,I)],
   ('caseof',cert,'pcert',[(0,'leaf',guard([eq(n,D)],eq(Len(V('leaf')),Z))),
                           (1,'step',guard([gt(n,D),eq(Len(step),L(2))],fields(step,['g','fs'],stepbody)))])))
 sol=V('sol')
 comp=V('co')
 compbody=guard([nat(a),nat(b),gt(a,I),gt(b,I),lt(a,n),lt(b,n),eq(C('mul',a,b),n)],L('composite'))
 F('check','input',iff(eq(Len(V('input')),D),fields(V('input'),['n','cert'],guard([nat(n)],
     ('caseof',cert,'claim',[(0,'sol',iff(C('prime',n,sol),L('prime'))),
       (1,'co',guard([gt(n,I),eq(Len(comp),D)],fields(comp,['a','b'],compbody))),
       (2,'missing',iff(eq(Len(V('missing')),Z),L('unknown')))])))))
 # Price-only educational comparison of modular power algorithms on valid bounded residues.
 F('power_demo','input',fields(V('input'),['g','e','n'],C('pow',g,e,n)))
 return f
CONSTS={'zero':0,'one':1,'two':2,'three':3,'four':4,'empty':(),'true':T,'false':F,'none':NONE,'prime':PRIME,'composite':COMP,'unknown':UNK}
LABELS={i:k for k,i in CONSTS.items() if type(i)==int}
COUNTS={'truth':2,'option':2,'order':3,'pcert':2,'claim':3,'prime':1,'composite':1,'unknown':1}
def compile_program(edition,slow=False,demo=False):
 defs=defs_for(edition,slow);prog={'entry':'power_demo' if demo else 'check','definitions':{}}
 for dn,(ps,root) in defs.items():
  sites={}
  def emit(e,scope):
   sid='s'+str(len(sites));sites[sid]=None;op,*a=e
   def E(c):return emit(c,scope)
   if op=='v':node=['local',scope[a[0]]]
   elif op=='l':node=['literal',LABELS[a[0]] if type(a[0])==int else a[0]]
   elif op=='call':node=['call',a[0],[E(x) for x in a[1]]]
   elif op=='tuple':node=['tuple',[E(x) for x in a[0]]]
   elif op=='let':node=['let',E(a[1]),emit(a[2],{**scope,a[0]:dn+'.'+sid})]
   elif op=='get':node=['get',E(a[0]),E(a[1])]
   elif op=='length':node=['length',E(a[0])]
   elif op=='prim':node=['prim',a[0],[E(a[1]),E(a[2])]]
   elif op=='caseof':
    subj,ch,arms=a;head=E(subj);branches=[]
    for j,(tag,binder,body) in enumerate(arms):
     inner={**scope,**({binder:dn+'.'+sid+'.b'+str(j)} if binder else {})}
     branches.append([tag,emit(body,inner)])
    node=['case_of',head,ch,branches,None]
   else:raise ValueError(op)
   sites[sid]=node;return sid
  r=emit(root,{p:dn+'.'+p for p in ps});prog['definitions'][dn]={'parameters':ps,'root':r,'sites':sites}
 return prog
def make_start(obj,name,edition,w=10_000_000,c=10_000_000,slow=False,demo=False):
 pool={};by={}
 def install(v,label=None):
  if v in by:return by[v]
  if type(v)==int:
   assert v>=0;row=v
  elif type(v)==tuple:row=['tuple',[install(x) for x in v]]
  elif isinstance(v,Case):row=['case',v.ch,COUNTS[v.ch],v.j,install(v.v)]
  else:raise ValueError(v)
  k=label or 'v'+str(len(pool));assert k not in pool
  by[v]=k;pool[k]=row;return k
 for k,v in CONSTS.items():install(v,k)
 root=install(obj);entry='power_demo' if demo else 'check'
 return {'batch':'DOT0319','start':name,'context':{'admission':'author','admission_map':'map','build':'old-wire-linux' if edition==3 else 'draft-e4-js','descriptors':{'canonical':'educational','hash':'candidate-label','profile':'a3b-pair' if edition==3 else 'a4-pair'},'export':'b','program':'pratt-checker','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':w,'C':c},'declarations':[[k,v] for k,v in COUNTS.items() if k not in ('truth','option','order')],'program':compile_program(edition,slow,demo),'selection':[entry,'entry',1],'builtin_pool':['empty','none']}
def bits(n):return max(1,n.bit_length())
def h(x):return bits(x) if type(x)==int else 1
def out(x):
 if type(x)==int:return x
 if isinstance(x,Case):return f'{x.ch}.{x.j}('+str(out(x.v))+')'
 return '⟨'+','.join(map(str,map(out,x)))+'⟩'
class Cut(Exception):pass
class PriceModel:
 def __init__(self,doc,cap=300000):
  self.doc=doc;self.W=self.C=self.E=0;self.rows=Counter();self.cap=cap;self.limit=doc['grant']['W'];self.climit=doc['grant']['C'];self.values={};self.last=None
  def get(l):
   if l in self.values:return self.values[l]
   r=doc['pool'][l]
   if type(r)==int:x=r
   elif r[0]=='tuple':x=tuple(get(k) for k in r[1])
   else:x=Case(r[1],r[3],get(r[4]))
   self.values[l]=x;return x
  for k in doc['pool']:get(k)
 def pay(self,row,w,c):
  self.last=(row,w,c)
  if self.E>=self.cap:raise Cut('event-cap')
  if self.W+w>self.limit:raise Cut('work')
  if self.C+c>self.climit:raise Cut('construction')
  self.E+=1;self.W+=w;self.C+=c;self.rows[row]+=1
 def run(self):
  self.pay('entry',1,0);return self.call(self.doc['program']['entry'],[self.values[self.doc['admissions']['input']]])
 def call(self,d,args):
  f=self.doc['program']['definitions'][d];return self.eval(d,f['root'],dict(zip((d+'.'+p for p in f['parameters']),args,strict=True)))
 def eval(self,d,s,env):
  op,*a=self.doc['program']['definitions'][d]['sites'][s]
  def E(c):return self.eval(d,c,env)
  if op=='local':self.pay(op,1,0);return env[a[0]]
  if op=='literal':self.pay(op,1,0);return self.values[a[0]]
  if op=='let':
   x=E(a[0]);return self.eval(d,a[1],{**env,d+'.'+s:x})
  if op=='call':
   xs=[E(k) for k in a[1]];self.pay(op,1,0);return self.call(a[0],xs)
  if op=='case_of':
   x=E(a[0])
   if not isinstance(x,Case) or x.ch!=a[1]:return NONE
   for i,(j,k) in enumerate(a[2]):
    if j==x.j:return self.eval(d,k,{**env,d+'.'+s+'.b'+str(i):x.v})
   raise AssertionError('coverage')
  if op=='tuple':
   x=tuple(E(k) for k in a[0]);self.pay(op,sum(map(h,x))+len(x)+1,len(x)+1);return x
  if op=='length':
   x=E(a[0])
   if type(x)==tuple:
    j=len(x);self.pay(op,1+bits(j),bits(j));return j
   self.pay(op,h(x)+1,0);return NONE
  if op=='get':
   x,i=E(a[0]),E(a[1])
   if type(x)==tuple and type(i)==int and 0<=i<len(x):self.pay(op,2+bits(i),0);return x[i]
   self.pay(op,h(x)+h(i)+1,0);return NONE
  if op=='prim':
   k=a[0];x,y=[E(c) for c in a[1]]
   if type(x)!=int or type(y)!=int:self.pay(k,h(x)+h(y)+1,0);return NONE
   u,v=bits(x),bits(y);m=max(u,v);p=bits(2*(u+v+2))
   if k=='compare':self.pay(k,u+v+4+4*p+(2*m if u==v else 0),2);return Case('order',0 if x<y else 1 if x==y else 2,())
   if k=='add':z=x+y;self.pay(k,u+v+3*(m+1)+4*p,bits(z));return z
   if k=='sub':z=max(x-y,0);self.pay(k,u+v+u+4*p+2*(m+1),bits(z));return z
   if k=='mul':z=x*y;self.pay(k,4*(u+v)+8*p+2*u*v,bits(z));return z
   if k=='divmod':
    assert y>0
    q,r=divmod(x,y);c=3+bits(q)+bits(r)
    R=u+4
    if u<v:w=u+v+R+8*p+2*R
    else:
     B0=v+1;K=max(1,u-v+1);w=u+v+R+B0+8*p+2*B0+2*K*(3*B0+1)+2*v+3
    self.pay(k,w,c);return (q,r)
  raise ValueError(op)
