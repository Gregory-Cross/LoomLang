"""Readable E3 program builder and exact-content/charge model.
Only Python stdlib; AST constructors mirror E3 sites, not an evaluator claim."""
import json, pathlib, functools, math
V=lambda n:('v',n)
L=lambda n:('lit',n)
C=lambda f,*a:('call',f,a)
T=lambda *a:('tuple',a)
def protect(a):
 e=a
 while e[0]=='let':e=e[3]
 return C('identity',a) if e[0]=='caseof' else a
G=lambda a,i:('get',protect(a),L(i))
N=lambda a:('length',protect(a))
P=lambda o,a,b:('prim',o,protect(a),protect(b))
A=lambda a,b:P('add',a,b)
S=lambda a,b:P('sub',a,b)
B=lambda n,a,b:('let',n,a,b)
Q=lambda a,b,l,e,g:('caseof',P('compare',a,b),l,e,g)
Z=L(0); O=L(1); E=L(())
EQ=lambda a,b:Q(a,b,Z,O,Z)
IF=lambda a,t,f:Q(a,O,f,t,f)
AND=lambda a,b:IF(a,b,Z)
LT=lambda a,b:Q(a,b,O,Z,Z)
LE=lambda a,b:Q(a,b,O,O,Z)
NAT=lambda a:EQ(a,a)
SZ=lambda a,n:EQ(N(a),L(n))
ISE=lambda a:SZ(a,0)
d={}
def D(name,ps,e):d[name]=(ps.split(),e)
x,y,z,h,k,v,l,r,a,b,f,t,ss,lo,hi=map(V,['x','y','z','h','k','v','l','r','a','b','f','t','ss','lo','hi'])
D('identity','x',x)
# Linked list: () or (value,tail).
D('list_ok','x',IF(ISE(x),O,IF(SZ(x,2),C('list_ok',G(x,1)),Z)))
D('reverse_into','x y',IF(ISE(x),y,C('reverse_into',G(x,1),T(G(x,0),y))))
D('queue_norm','f r',IF(ISE(f),T(C('reverse_into',r,E),E),T(f,r)))
D('queue_push','x v',C('queue_norm',G(x,0),T(v,G(x,1))))
D('queue_pop','x',B('f',G(x,0),IF(ISE(f),E,T(G(f,0),C('queue_norm',G(f,1),G(x,1))))))
D('queue_ok','x',IF(SZ(x,2),AND(C('list_ok',G(x,0)),AND(C('list_ok',G(x,1)),IF(ISE(G(x,0)),ISE(G(x,1)),O))),Z))
# Leftist heap.
D('rank','h',IF(ISE(h),Z,G(h,1)))
D('heap_make','k l r',Q(C('rank',l),C('rank',r),T(k,A(O,C('rank',l)),r,l),T(k,A(O,C('rank',r)),l,r),T(k,A(O,C('rank',r)),l,r)))
D('heap_meld','x y',IF(ISE(x),y,IF(ISE(y),x,
 IF(LE(G(x,0),G(y,0)),C('heap_make',G(x,0),G(x,2),C('heap_meld',G(x,3),y)),C('heap_make',G(y,0),G(y,2),C('heap_meld',x,G(y,3)))))))
D('heap_push','h k',C('heap_meld',h,T(k,O,E,E)))
D('heap_pop','h',IF(ISE(h),E,T(G(h,0),C('heap_meld',G(h,2),G(h,3)))))
D('heap_min','h',IF(ISE(h),E,T(G(h,0))))
D('heap_child_ok','k h',IF(ISE(h),O,AND(LE(k,G(h,0)),C('heap_ok',h))))
D('heap_ok','h',IF(ISE(h),O,IF(SZ(h,4),
 AND(NAT(G(h,0)),AND(NAT(G(h,1)),AND(EQ(G(h,1),A(O,C('rank',G(h,3)))),
 AND(LE(C('rank',G(h,3)),C('rank',G(h,2))),AND(C('heap_child_ok',G(h,0),G(h,2)),C('heap_child_ok',G(h,0),G(h,3))))))),Z)))
# AVL map (key, value, height, left, right), strict BST.
D('height','h',IF(ISE(h),Z,G(h,2)))
D('max_nat','a b',IF(LE(a,b),b,a))
D('map_node','k v l r',T(k,v,A(O,C('max_nat',C('height',l),C('height',r))),l,r))
# Rebancing from child trees (valid AVL, height growth at most 1). Two rotations.
D('rotate_l','k v l r',C('map_node',G(r,0),G(r,1),C('map_node',k,v,l,G(r,3)),G(r,4)))
D('rotate_r','k v l r',C('map_node',G(l,0),G(l,1),G(l,3),C('map_node',k,v,G(l,4),r)))
D('balance','k v l r',IF(LT(A(O,C('height',r)),C('height',l)),
 IF(LE(C('height',G(l,4)),C('height',G(l,3))),C('rotate_r',k,v,l,r),
 C('rotate_r',k,v,C('rotate_l',G(l,0),G(l,1),G(l,3),G(l,4)),r)),
 IF(LT(A(O,C('height',l)),C('height',r)),
 IF(LE(C('height',G(r,3)),C('height',G(r,4))),C('rotate_l',k,v,l,r),
 C('rotate_l',k,v,l,C('rotate_r',G(r,0),G(r,1),G(r,3),G(r,4)))),C('map_node',k,v,l,r))))
D('map_insert','h k v',IF(ISE(h),C('map_node',k,v,E,E),
 Q(k,G(h,0),C('balance',G(h,0),G(h,1),C('map_insert',G(h,3),k,v),G(h,4)),
 C('map_node',k,v,G(h,3),G(h,4)),C('balance',G(h,0),G(h,1),G(h,3),C('map_insert',G(h,4),k,v)))))
D('map_get','h k',IF(ISE(h),E,Q(k,G(h,0),C('map_get',G(h,3),k),T(G(h,1)),C('map_get',G(h,4),k))))
# Bound arguments optional singleton tuples, no sentinel-key arithmetic.
D('bound_lo','lo k',IF(ISE(lo),O,LT(G(lo,0),k)))
D('bound_hi','hi k',IF(ISE(hi),O,LT(k,G(hi,0))))
def all_of(*terms):
 e=O
 for term in reversed(terms):e=AND(term,e)
 return e
map_conditions=all_of(NAT(k),NAT(G(h,2)),C('bound_lo',lo,k),C('bound_hi',hi,k),
 EQ(G(h,2),A(O,C('max_nat',C('height',l),C('height',r)))),
 LE(C('height',l),A(O,C('height',r))),LE(C('height',r),A(O,C('height',l))),
 C('map_check',l,lo,T(k)),C('map_check',r,T(k),hi))
D('map_check','h lo hi',IF(ISE(h),O,IF(SZ(h,5),B('k',G(h,0),B('l',G(h,3),B('r',G(h,4),map_conditions))),Z)))
D('map_ok','h',C('map_check',h,E,E))
D('set_add','h k',C('map_insert',h,k,O))
D('set_has','h k',EQ(N(C('map_get',h,k)),O))
D('set_values','h',IF(ISE(h),O,AND(EQ(G(h,1),O),AND(C('set_values',G(h,3)),C('set_values',G(h,4))))))
D('set_ok','h',AND(C('map_ok',h),C('set_values',h)))
# Count equal natural entries from an admitted list; no destructive state.
D('count_step','h k',B('x',C('map_get',h,k),C('map_insert',h,k,IF(ISE(x),O,A(G(x,0),O)))))
D('count_list','x h',IF(ISE(x),h,C('count_list',G(x,1),C('count_step',h,G(x,0)))))
PUBLIC=['queue_push','queue_pop','queue_ok','heap_push','heap_pop','heap_min','heap_meld','heap_ok','map_insert','map_get','map_ok','set_add','set_has','set_ok','count_list']
def wrapper(op):
 ps=d[op][0];return dict(d,main=(['input'],C(op,*[G(V('input'),i) for i in range(len(ps))])))
def deps(defs,name):
 out=set()
 def walk(e):
  if not isinstance(e,tuple):return
  if e and e[0]=='call':
   scan(e[1])
  for a in e[1:] if e and isinstance(e[0],str) else e:walk(a)
 def scan(f):
  if f in out:return
  out.add(f);walk(defs[f][1])
 scan(name);return out

class Meter:
 def __init__(self,defs=d): self.defs=defs;self.W=self.C=self.events=0
 def pay(self,w,c=0):self.W+=w;self.C+=c;self.events+=1
 def call(self,f,*args):
  ps,e=self.defs[f];return self.eval(e,dict(zip(ps,args,strict=True)))
 def eval(self,e,env):
  op,*a=e;E=lambda x:self.eval(x,env)
  bits=lambda x:max(1,x.bit_length())
  h=lambda x:bits(x) if type(x)==int else 1
  if op=='v':self.pay(1);return env[a[0]]
  if op=='lit':self.pay(1);return a[0]
  if op=='call':
   vs=[E(x) for x in a[1]];self.pay(1);return self.call(a[0],*vs)
  if op=='let':
   x=E(a[1]);return self.eval(a[2],dict(env,**{a[0]:x}))
  if op=='tuple':
   vs=tuple(E(x) for x in a[0]);self.pay(sum(map(h,vs))+len(vs)+1,len(vs)+1);return vs
  if op=='length':
   x=E(a[0])
   if type(x)==tuple:self.pay(1+bits(len(x)),bits(len(x)));return len(x)
   self.pay(h(x)+1);return None
  if op=='get':
   x,i=map(E,a)
   if type(x)==tuple and type(i)==int and i<len(x):self.pay(2+bits(i));return x[i]
   self.pay(h(x)+h(i)+1);return None
  if op=='prim':
   p,x,y=a[0],E(a[1]),E(a[2])
   if type(x)!=int or type(y)!=int:self.pay(h(x)+h(y)+1);return None
   a,b=h(x),h(y);m=max(a,b);s=bits(2*(a+b+2))
   if p=='compare':self.pay(a+b+3+4*s+1+(2*m if a==b else 0),2);return ('order',0 if x<y else 1 if x==y else 2)
   if p=='add':z=x+y;self.pay(a+b+3*(m+1)+4*s,bits(z));return z
   if p=='sub':z=max(0,x-y);self.pay(a+b+a+4*s+2*(m+1),bits(z));return z
   raise ValueError(p)
  if op=='caseof':
   t=E(a[0]);return E(a[1+t[1]]) if type(t)==tuple and len(t)==2 and t[0]=='order' else None
  raise ValueError(e)
def run(op,*args):
 m=Meter(wrapper(op));m.pay(1);v=m.call('main',tuple(args));return v,(m.W,m.C,m.events)
def make_start(op,args,W,C,key):
 defs=wrapper(op);pool={'zero':0,'one':1,'empty':['tuple',[]]}
 memo={0:'zero',1:'one',():'empty'}
 def val(x):
  if x in memo:return memo[x]
  item=x if type(x)==int else ['tuple',[val(a) for a in x]]
  key='p'+str(len(pool));pool[key]=item;memo[x]=key;return key
 out={}
 for name in sorted(deps(defs,'main')):
  ps,e=defs[name];sites={}
  def emit(e,env):
   s='s'+str(len(sites));sites[s]=None;op,*a=e;E=lambda x:emit(x,env)
   if op=='v':node=['local',env[a[0]]]
   elif op=='lit':node=['literal',val(a[0])]
   elif op=='call':node=['call',a[0],[E(x) for x in a[1]]]
   elif op=='tuple':node=['tuple',[E(x) for x in a[0]]]
   elif op=='get':node=['get',E(a[0]),E(a[1])]
   elif op=='length':node=['length',E(a[0])]
   elif op=='prim':node=['prim',a[0],[E(a[1]),E(a[2])]]
   elif op=='let':node=['let',E(a[1]),emit(a[2],dict(env,**{a[0]:name+'.'+s}))]
   elif op=='caseof':node=['case_of',E(a[0]),'order',[[i,E(b)]for i,b in enumerate(a[1:])],None]
   else:raise ValueError(e)
   sites[s]=node;return s
  root=emit(e,{p:name+'.'+p for p in ps})
  out[name]={'parameters':ps,'root':root,'sites':sites}
 ar=val(tuple(args))
 return dict(batch='DOT0427',start=key,context=dict(admission='dot0427',admission_map='dot0427-map',build='workshop-0302',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program=op,schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'input':ar},offered=['input'],grant={'W':W,'C':C},declarations=[],program={'entry':'main','definitions':out},selection=['main','entry',1],builtin_pool=[])
def encode(x):return (json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def show(x):
 if type(x)==int:return x
 if type(x)==tuple:return '⟨'+','.join(map(str,map(show,x)))+'⟩'
 return None
def linked(xs):
 r=()
 for e in reversed(xs):r=e,r
 return r
def entries(h):
 if not h:return []
 return entries(h[3])+[(h[0],h[1])]+entries(h[4])
