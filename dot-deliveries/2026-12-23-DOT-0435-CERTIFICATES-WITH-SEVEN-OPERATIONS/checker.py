"""Candidate resolved graph generator and exact funded paid-event model for 0435.
No actual native evaluator, no admission/record representation proof. Only natural/tuple
well-shaped inputs in scope. Each model event emits a compact tariff ledger."""
import hashlib,json,pathlib,time,sys,math,copy,collections,resource
V=lambda x:('var',x)
L=lambda x:('lit',x)
C=lambda f,*a:('call',f,a)
P=lambda f,a,b:('prim',f,a,b)
G=lambda a,b:('get',a,b)
T=lambda *a:('tuple',a)
Len=lambda a:('length',a)
Let=lambda x,a,b:('let',x,a,b)
If=lambda a,b,t,y,n:('if',a,b,t,y,n)
Eq=lambda a,b,y=L(1),n=L(0):If(a,b,1,y,n)
Lt=lambda a,b,y=L(1),n=L(0):If(a,b,0,y,n)
Le=lambda a,b,y=L(1),n=L(0):If(a,b,(0,1),y,n)
Add=lambda a,b:P('add',a,b)
Sub=lambda a,b:P('sub',a,b)
def All(*a):
 if not a:return L(1)
 return Eq(a[0],L(1),All(*a[1:]),L(0))
def enc(o):return (json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
B=lambda n:max(1,n.bit_length())
h=lambda v:B(v) if type(v)==int else 1
class Program:
 def __init__(self,profile):
  self.profile=profile;self.defs={};self.old=profile=='a3b-pair'
 def d(self,n,p,b):self.defs[n]=(p.split(),b)
 def mul(self,a,b):return C('oldmul',a,b,L(1),a) if self.old else P('mul',a,b)
 # Avoid evaluating a twice in oldmul wrapper: all callers may use expressions.
 def m(self,a,b):return C('mulwrap',a,b) if self.old else P('mul',a,b)
 def dv(self,a,b):return C('olddivwrap',a,b) if self.old else P('divmod',a,b)
 def rem(self,a,b):return G(self.dv(a,b),L(1))
 def shl(self,a,b):return C('oldshl',a,b) if self.old else P('shl',a,b)
 def shr(self,a,b):return C('oldshr',a,b) if self.old else P('shr',a,b)
 def bitand(self,a,b):return C('oldand',a,b,L(1),L(0)) if self.old else P('and',a,b)
 def bor(self,a,b):return Sub(Add(a,b),self.bitand(a,b)) if self.old else P('or',a,b)
 def common(self):
  if not self.old:return
  x,y,p,v,z,r,q,e,k,a,b,n,c=map(V,'xypvzrqekabnc')
  self.d('mulwrap','x y',C('oldmul',x,y,L(1),x))
  self.d('oldmul','x y p v',Lt(y,p,T(L(0),y),Let('z',C('oldmul',x,y,Add(p,p),Add(v,v)),Let('r',G(z,L(1)),Lt(r,p,z,T(Add(G(z,L(0)),v),Sub(r,p)))))))
  # mulwrap above must extract product; amend once before running.
  self.d('mulwrap','x y',G(C('oldmul',x,y,L(1),x),L(0)))
  self.d('olddivwrap','x y',Eq(y,L(0),T(L(0),x),C('olddiv',x,y,L(1))))
  self.d('olddiv','x y p',Lt(x,y,T(L(0),x),Let('z',C('olddiv',x,Add(y,y),Add(p,p)),Let('r',G(z,L(1)),Lt(r,y,z,T(Add(G(z,L(0)),p),Sub(r,y)))))))
  self.d('oldshl','x y',Eq(y,L(0),x,C('oldshl',Add(x,x),Sub(y,L(1)))))
  self.d('oldshr','x y',Eq(y,L(0),x,C('oldshr',G(C('olddivwrap',x,L(2)),L(0)),Sub(y,L(1)))))
  self.d('oldand','x y p c',Eq(x,L(0),c,Eq(y,L(0),c,Let('a',C('olddivwrap',x,L(2)),Let('b',C('olddivwrap',y,L(2)),Let('v',Eq(G(a,L(1)),L(1),Eq(G(b,L(1)),L(1),Add(c,p),c),c),C('oldand',G(a,L(0)),G(b,L(0)),Add(p,p),v)))))))
 def primes(self):
  x,y,n,e,a,q,k,z,r,rows,i,target=map(V,['x','y','n','e','a','q','k','z','r','rows','i','target'])
  self.d('powmod','a e n',Eq(e,L(0),L(1),Let('z',C('powmod',a,self.shr(e,L(1)),n),Let('r',self.rem(self.m(z,z),n),Eq(self.bitand(e,L(1)),L(0),r,self.rem(self.m(r,a),n))))))
  self.d('gcd','x y',Eq(y,L(0),x,C('gcd',y,self.rem(x,y))))
  self.d('prime_step','q n k a',All(Lt(L(1),q),Lt(L(0),k),Eq(n,Add(self.m(k,q),L(1))),Lt(n,self.m(q,q)),Lt(L(1),a),Lt(a,n),Eq(C('powmod',a,Sub(n,L(1)),n),L(1)),Eq(C('gcd',Sub(C('powmod',a,k,n),L(1)),n),L(1))))
  self.d('prime_loop','rows i q target',Eq(i,Len(rows),Eq(q,target),Let('r',G(rows,i),Eq(C('prime_step',q,G(r,L(0)),G(r,L(1)),G(r,L(2))),L(1),C('prime_loop',rows,Add(i,L(1)),G(r,L(0)),target),L(0)))))
 def packs(self):
  row,i,a,j,z,n,bound=map(V,['row','i','a','j','z','n','bound'])
  self.d('pack_loop','row i z',Eq(i,L(0),z,C('pack_loop',row,Sub(i,L(1)),Add(self.shl(z,L(22)),G(row,Sub(i,L(1)))))))
  self.d('pack','row',C('pack_loop',row,Len(row),L(0)))
  self.d('digits','row i n bound',Eq(i,n,L(1),Lt(G(row,i),bound,C('digits',row,Add(i,L(1)),n,bound),L(0))))
  self.d('bounded','row n bound',All(Eq(Len(row),n),C('digits',row,L(0),n,bound)))
 def matrix(self,N):
  self.packs()
  a,b,c,bp,i,n,z,row=map(V,['a','b','c','bp','i','n','z','row'])
  self.d('verify_b','b bp i',Eq(i,L(N),L(1),Let('row',G(b,i),Eq(All(C('bounded',row,L(N),L(256)),Eq(C('pack',row),G(bp,i))),L(1),C('verify_b',b,bp,Add(i,L(1))),L(0)))))
  self.d('sumrow','row bp i z',Eq(i,L(N),z,C('sumrow',row,bp,Add(i,L(1)),Add(z,self.m(G(row,i),G(bp,i))))))
  self.d('verify_ac','a c bp i',Eq(i,L(N),L(1),Eq(All(C('bounded',G(a,i),L(N),L(256)),C('bounded',G(c,i),L(N),L(2**22)),Eq(C('pack',G(c,i)),C('sumrow',G(a,i),bp,L(0),L(0)))),L(1),C('verify_ac',a,c,bp,Add(i,L(1))),L(0))))
  self.d('entrypoint','a',All(*(Eq(Len(G(a,L(i))),L(N)) for i in range(4)),C('verify_b',G(a,L(1)),G(a,L(3)),L(0)),C('verify_ac',G(a,L(0)),G(a,L(2)),G(a,L(3)),L(0))))
 def poly(self):
  self.packs();a=V('a');u,v,w=(G(a,L(i)) for i in range(3))
  self.d('entrypoint','a',All(C('bounded',u,L(32),L(256)),C('bounded',v,L(32),L(256)),C('bounded',w,L(63),L(2**22)),Eq(C('pack',w),self.m(C('pack',u),C('pack',v)))))
 def graph(self,N):
  rows,c0,c1,c2,i,mask,col,bit,a=map(V,['rows','c0','c1','c2','i','mask','col','bit','a'])
  self.d('check_rows','rows c0 c1 c2 i',Eq(i,L(N),L(1),Let('bit',self.shl(L(1),i),Let('mask',G(rows,i),Let('col',Eq(self.bitand(c0,bit),L(0),Eq(self.bitand(c1,bit),L(0),c2,c1),c0),Eq(All(Lt(mask,L(2**N)),Eq(self.bitand(col,mask),L(0))),L(1),C('check_rows',rows,c0,c1,c2,Add(i,L(1))),L(0)))))))
  self.d('entrypoint','a',Let('rows',G(a,L(0)),Let('c0',G(a,L(1)),Let('c1',G(a,L(2)),Let('c2',G(a,L(3)),All(Eq(Len(rows),L(N)),*(Lt(c,L(2**N)) for c in (c0,c1,c2)),Eq(self.bitand(c0,c1),L(0)),Eq(self.bitand(c0,c2),L(0)),Eq(self.bitand(c1,c2),L(0)),Eq(self.bor(self.bor(c0,c1),c2),L(2**N-1)),C('check_rows',rows,c0,c1,c2,L(0))))))))
 def prime(self):
  self.primes();a=V('a');self.d('entrypoint','a',C('prime_loop',G(a,L(0)),L(0),L(2),G(a,L(1))))
 def factor(self):
  self.primes();a=V('a')
  self.d('entrypoint','a',All(Eq(self.m(G(a,L(1)),G(a,L(2))),G(a,L(0))),C('prime_loop',G(a,L(3)),L(0),L(2),G(a,L(1))),C('prime_loop',G(a,L(4)),L(0),L(2),G(a,L(2)))))
 def document(self,data,key,W=10**15,C=10**12):
  pool={};labels={}
  def lit(x):
   if isinstance(x,list):x=tuple(map(tu,x))
   if x in labels:return labels[x]
   val=x if type(x)==int else ['tuple',[lit(y) for y in x]]
   k='v'+str(len(pool));pool[k]=val;labels[x]=k;return k
  defs={}
  for name,(params,body) in self.defs.items():
   sites={}
   def isanalysis(t):return t[0]=='if' or t[0]=='let' and isanalysis(t[3])
   def gen(t,e):
    # B14 live primitive/length/get ending analysis must be obtained first.
    ix={'prim':(2,3),'get':(1,2),'length':(1,)}.get(t[0],())
    if any(isanalysis(t[k])for k in ix):
     z=list(t);bindings=[]
     for k in ix:
      if isanalysis(t[k]):
       nm='temporary_'+str(len(sites))+'_'+str(k);bindings.append((nm,t[k]));z[k]=V(nm)
     t=tuple(z)
     for nm,v in reversed(bindings):t=Let(nm,v,t)
     return gen(t,e)
    i='s'+str(len(sites));sites[i]=None;typ=t[0]
    if typ=='var':z=['local',e[t[1]]]
    elif typ=='lit':z=['literal',lit(t[1])]
    elif typ=='call':z=['call',t[1],[gen(a,e)for a in t[2]]]
    elif typ=='prim':z=['prim',t[1],[gen(t[2],e),gen(t[3],e)]]
    elif typ=='get':z=['get',gen(t[1],e),gen(t[2],e)]
    elif typ=='tuple':z=['tuple',[gen(a,e)for a in t[1]]]
    elif typ=='length':z=['length',gen(t[1],e)]
    elif typ=='let':z=['let',gen(t[2],e),gen(t[3],e|{t[1]:name+'.'+i})]
    elif typ=='if':
     ts=(t[3],) if type(t[3])==int else t[3];z=['case_of',gen(P('compare',t[1],t[2]),e),'order',[[tag,gen(t[4],e)] for tag in ts],gen(t[5],e)]
    else:raise ValueError(typ)
    sites[i]=z;return i
   defs[name]=dict(parameters=params,sites=sites,root=gen(body,{x:name+'.'+x for x in params}))
  root=lit(tu(data));empty=lit(())
  for ch,count in [('order',3),('option',2)]:
   for z in range(count):pool['builtin_'+ch+str(z)]=['case',ch,count,z,empty]
  return dict(batch='DOT0435',start=key,context=dict(admission='cert',admission_map='map',build='proposal-unqualified',descriptors=dict(canonical='K0',hash='H0',profile=self.profile),export='b',program=key,schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'input':root},offered=['input'],grant={'W':W,'C':C},declarations=[],program=dict(definitions=defs,entry='entrypoint'),selection=['entrypoint','entry',1],builtin_pool=[k for k in pool if k.startswith('builtin_')])

def tu(x):return tuple(map(tu,x)) if isinstance(x,(tuple,list)) else x
class Budget(Exception):pass
class Model:
 def __init__(self,doc,high=False,cap=2_000_000,secs=20):
  self.doc=doc;self.high=high;self.cap=cap;self.end=time.monotonic()+secs;self.hash=hashlib.sha256();self.N=self.W=self.C=self.bytes=self.delta=self.forms=0;self.rows=collections.Counter();self.pool={};self.t0=time.monotonic()
 def pay(self,row,w,c,forms=0,delta=0):
  if self.N>=self.cap or (self.N%128==0 and time.monotonic()>self.end):raise Budget()
  self.N+=1;self.W+=w;self.C+=c;self.forms+=forms;self.delta+=delta;self.rows[row]+=1
  v=enc([row,w,c]);self.bytes+=len(v);self.hash.update(v)
 def val(self,k):
  if k not in self.pool:
   x=self.doc['pool'][k];self.pool[k]=x if type(x)==int else tuple(self.val(s)for s in x[1]) if x[0]=='tuple' else ('case',x[1],x[3])
  return self.pool[k]
 def prim(self,op,x,y):
  if type(x)!=int or type(y)!=int:self.pay(op+'.wrong-kind',h(x)+h(y)+1,0);return ('case','option',0)
  a,b=B(x),B(y);m=max(a,b);p=B(2*(a+b+2));row=op+'.natural';forms=1;delta=0
  if op=='add':z=x+y;w=a+b+(m+1)+4*p+2*(m+1);c=B(z)
  elif op=='sub':z=max(x-y,0);w=a+b+a+4*p+2*(m+1);c=B(z)
  elif op=='compare':z=('case','order',(x>y)-(x<y)+1);w=a+b+3+4*p+1+(2*m if a==b else 0);c=2;row='compare.same-width'if a==b else'compare.different-width'
  elif op=='mul':z=x*y;R=a+b;w=a+b+R+8*p+2*(a*b+R);c=B(z)
  elif op=='divmod':
   if y==0:z=(0,x);w=a+b+4;c=3;forms=1;row='divmod.zero'
   elif a<b:z=divmod(x,y);R=a+4;w=a+b+R+8*p+2*R;c=R;forms=3;row='divmod.short'
   else:
    z=divmod(x,y);K=a-b+1;D=b+1;R=a+4;w=a+b+R+D+8*p+2*D+2*K*(3*D+1)+2*b+3;c=3+B(z[0])+B(z[1]);forms=3;row='divmod.funded'
  elif op=='shl':
   if y>1000000:raise Budget()
   R=a+2**b-1;p=B(2*(R+2));z=x<<y;w=a+b+R+4*p+b+1+R;c=B(z)
  elif op=='shr':
   z=x>>y;p=B(2*(a+2))
   if b>B(a):R=1;g=1
   else:R=max(1,a-(0 if b==1 else 2**(b-1)));g=b+R
   w=a+b+R+4*p+g;c=B(z)
  elif op in ('and','or','xor'):
   R=min(a,b)if op=='and'else m;z=x&y if op=='and'else x|y if op=='or'else x^y;delta=2*(m+1)-(R+1);w=a+b+R+4*p+R+1+(delta if self.high else 0);c=B(z)
  else:raise ValueError(op)
  self.pay(row,w,c,forms,delta);return z
 def call(self,name,args):
  d=self.doc['program']['definitions'][name];env={name+'.'+p:v for p,v in zip(d['parameters'],args)}
  return self.eval(name,d['root'],env)
 def eval(self,name,i,e):
  s=self.doc['program']['definitions'][name]['sites'][i];t=s[0]
  ev=lambda child:self.eval(name,child,e)
  if t=='literal':self.pay('literal.read',1,0);return self.val(s[1])
  if t=='local':self.pay('local.read',1,0);return e[s[1]]
  if t=='call':a=tuple(ev(x)for x in s[2]);self.pay('call.ordinary',1,0);return self.call(s[1],a)
  if t=='let':v=ev(s[1]);return self.eval(name,s[2],e|{name+'.'+i:v})
  if t=='prim':x,y=map(ev,s[2]);return self.prim(s[1],x,y)
  if t=='case_of':
   v=ev(s[1]);return ev(next((x for j,x in s[3] if v==('case',s[2],j)),s[4])) if isinstance(v,tuple)and v[:2]==('case',s[2])else('case','option',0)
  if t=='get':
   x=ev(s[1]);y=ev(s[2]);ok=isinstance(x,tuple)and (not x or x[0]!='case')and type(y)==int
   if ok and y<len(x):self.pay('get.inside',2+B(y),0);return x[y]
   self.pay('get.outside' if ok else'get.wrong-kind',h(x)+h(y)+1,0);return('case','option',0)
  if t=='length':
   x=ev(s[1])
   if isinstance(x,tuple)and(not x or x[0]!='case'):n=len(x);self.pay('length.tuple',1+B(n),B(n),1);return n
   self.pay('length.wrong-kind',h(x)+1,0);return('case','option',0)
  if t=='tuple':
   a=tuple(ev(x)for x in s[1]);self.pay('tuple.form',sum(map(h,a))+len(a)+1,len(a)+1,1);return a
  raise ValueError(s)
 def run(self):
  try:
   self.pay('top.entry',1,0);z=self.call('entrypoint',(self.val(self.doc['admissions']['input']),));status='RETURN'
   b=enc(['return',z]);self.bytes+=len(b);self.hash.update(b)
  except Budget:z=None;status='CAP'
  return dict(status=status,result=z,W=self.W,C=self.C,events=self.N,formations=self.forms,compact_bytes=self.bytes,compact_sha256=self.hash.hexdigest(),boolean_high_extra_W=self.delta,elapsed_s=round(time.monotonic()-self.t0,6),rows=dict(sorted(self.rows.items())))
