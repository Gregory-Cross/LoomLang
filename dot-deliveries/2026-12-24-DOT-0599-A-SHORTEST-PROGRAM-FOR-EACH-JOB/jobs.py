"""Twelve clear paired programs in an expression builder for Loom written JSON.
Only source-generation, no evaluator imported. All data are natural/tuple."""
import json,math,hashlib,sys
from pathlib import Path
L=lambda x:('local',x)
N=lambda x:('num',x)
O=lambda op,a,b:('prim',op,a,b)
A=lambda a,b:O('add',a,b)
S=lambda a,b:O('sub',a,b)
C=lambda f,*xs:('call',f,xs)
T=lambda *xs:('tuple',xs)
G=lambda t,i:('get',t,i)
Z=lambda t:('length',t)
B=lambda name,x,y:('let',name,x,y)
Q=lambda a,b,lt,eq,gt:('comparechoose',a,b,lt,eq,gt)
zero=N(0);one=N(1);two=N(2);empty=T()
EQ=lambda a,b,y,n:Q(a,b,n,y,n)
LT=lambda a,b,y,n:Q(a,b,y,n,n)
LE=lambda a,b,y,n:Q(a,b,y,y,n)
V=lambda *xs:tuple(map(L,xs))
def F(params,body):return (params.split(),body)
def fst(x):return G(x,zero)
def snd(x):return G(x,one)
def input_fields(*names):
 def wrap(expr):
  for i,k in reversed(list(enumerate(names))):expr=B(k,G(L('input'),N(i)),expr)
  return F('input',expr)
 return wrap
def remainder(e4):
 x,y,q=V('x','y','q')
 if e4:return {'rem':F('x y',snd(O('divmod',x,y)))}
 return {'rem':F('x y',LT(x,y,x,C('rem',S(x,y),y)))}
def divpair(e4):
 x,y,q=V('x','y','q')
 if e4:return {'divide':F('x y',O('divmod',x,y))}
 return {'divide':F('x y',C('divide_loop',x,y,zero)),
 'divide_loop':F('x y q',LT(x,y,T(q,x),C('divide_loop',S(x,y),y,A(q,one))))}
def multiply(e4):
 x,y,s=V('x','y','s')
 if e4:return {'times':F('x y',O('mul',x,y))}
 return {'times':F('x y',C('mul_loop',x,y,zero)),
 'mul_loop':F('x y s',EQ(y,zero,s,C('mul_loop',x,S(y,one),A(s,x))))}
def program(job,e4):
 x,y,n,i,a,b,s,r,m,p,q,t,z,lo,hi=V('x','y','n','i','a','b','s','r','m','p','q','t','z','lo','hi')
 if job=='gcd':
  if e4:return {'main':input_fields('x','y')(C('gcd',x,y)),**remainder(True),'gcd':F('x y',EQ(y,zero,x,C('gcd',y,C('rem',x,y))))}
  return {'main':input_fields('x','y')(C('gcd',x,y)),'gcd':F('x y',EQ(y,zero,x,Q(x,y,C('gcd',y,x),x,C('gcd',S(x,y),y))))}
 if job=='powmod':
  base={'main':input_fields('x','n','m')(C('power',x,n,m,one)),**remainder(e4),**multiply(e4)}
  if not e4:
   base['power']=F('x n m a',EQ(n,zero,a,C('power',x,S(n,one),m,C('rem',C('times',a,x),m))))
  else:
   # Obtain half exponent and low bit without copying a value into two sites.
   odd=O('and',n,one);half=O('shr',n,one);nextx=C('rem',C('times',x,x),m)
   base['power']=F('x n m a',EQ(n,zero,a,B('b',odd,B('q',half,B('z',nextx,
     EQ(b,zero,C('power',z,q,m,a),C('power',z,q,m,C('rem',C('times',a,x),m))))))))
  return base
 if job=='sqrt':
  if not e4:return {'main':F('input',C('root',L('input'),one,zero)),'root':F('x y r',LT(x,y,r,C('root',S(x,y),A(y,two),A(r,one))))}
  return {'main':F('input',C('root',L('input'),zero,A(L('input'),one))),
   'root':F('x lo hi',LE(S(hi,lo),one,lo,B('m',fst(O('divmod',A(lo,hi),two)),LE(O('mul',m,m),x,C('root',x,m,hi),C('root',x,lo,m)))))}
 if job=='digits10':
  # Digits low-to-high as nested pairs; a single zero digit for x=0.
  return {'main':F('input',C('digits',L('input'))),**divpair(e4),
   'digits':F('x',B('p',C('divide',x,N(10)),B('q',fst(p),B('r',snd(p),EQ(q,zero,T(r,empty),T(r,C('digits',q)))))))}
 if job=='ones':
  if not e4:return {'main':F('input',C('walk',L('input'),zero,zero,Z(L('input')))),
   'walk':F('x i s n',LT(i,n,C('walk',x,A(i,one),A(s,G(x,i)),n),s))}
  return {'main':F('input',C('walk',L('input'),zero)),
   'walk':F('x s',EQ(x,zero,s,C('walk',O('shr',x,one),A(s,O('and',x,one)))))}
 if job=='parity':
  if not e4:return {'main':F('input',C('walk',L('input'),zero,zero,Z(L('input')))),
   'walk':F('x i s n',LT(i,n,B('b',G(x,i),EQ(b,zero,C('walk',x,A(i,one),s,n),C('walk',x,A(i,one),S(one,s),n))),s))}
  return {'main':input_fields('x','n')(C('fold',x,one,n)),
   'fold':F('x i n',LT(i,n,C('fold',O('xor',x,O('shr',x,i)),A(i,i),n),O('and',x,one)))}
 if job=='testset':
  if not e4:return {'main':input_fields('x','p')(T(G(x,p),C('pack',x,p,Z(x),zero))),
   'pack':F('x p i s',EQ(i,zero,s,B('a',S(i,one),EQ(a,p,C('pack',x,p,a,A(A(s,s),one)),C('pack',x,p,a,A(A(s,s),G(x,a)))))))}
  return {'main':input_fields('x','p')(T(O('and',O('shr',x,p),one),O('or',x,O('shl',one,p))))}
 if job=='membership':
  if not e4:return {'main':input_fields('x','p')(C('scan',x,p,zero,Z(x))),
   'scan':F('x p i n',LT(i,n,EQ(G(x,i),p,one,C('scan',x,p,A(i,one),n)),zero))}
  return {'main':input_fields('x','p')(O('and',O('shr',x,p),one))}
 if job=='reverse':
  return {'main':F('input',C('walk',L('input'),zero,empty,Z(L('input')))),
   'walk':F('x i s n',LT(i,n,C('walk',x,A(i,one),T(G(x,i),s),n),s))}
 if job=='max':
  return {'main':F('input',C('walk',L('input'),one,G(L('input'),zero),Z(L('input')))),
   'walk':F('x i s n',LT(i,n,B('b',G(x,i),LT(s,b,C('walk',x,A(i,one),b,n),C('walk',x,A(i,one),s,n))),s))}
 if job=='dot':
  return {'main':input_fields('x','y')(C('walk',x,y,zero,zero,Z(x))),**multiply(e4),
   'walk':F('x y i s n',LT(i,n,C('walk',x,y,A(i,one),A(s,C('times',G(x,i),G(y,i))),n),s))}
 if job=='lex':
  if not e4:return {'main':input_fields('x','y')(C('lex',x,y,zero,Z(x))),
   'lex':F('x y i n',LT(i,n,Q(G(x,i),G(y,i),zero,C('lex',x,y,A(i,one),n),two),one))}
  return {'main':input_fields('x','y')(Q(x,y,zero,one,two))}
 raise ValueError(job)

JOBS=('gcd','powmod','sqrt','digits10','ones','parity','testset','membership','reverse','max','dot','lex')
def nested(xs):
 out=[]
 for x in reversed(xs):out=[x,out]
 return out
def bits(v):return max(1,v.bit_length())
def render(x):return x if type(x)==int else '⟨'+','.join(str(render(v)) for v in x)+'⟩'
def case(job,n,e4,control='base'):
 w=sum((1<<i) for i in range(n) if i%2==0)|1<<(n-1);low=[(w>>i)&1 for i in range(n)]
 if job=='gcd':v=[3*n+1,n];want=math.gcd(*v)
 elif job=='powmod':v=[3,n,17];want=pow(*v)
 elif job=='sqrt':v=n*n+n;want=math.isqrt(v)
 elif job=='digits10':v=137*n+9;want=nested(map_int_reversed(v))
 elif job=='ones':v=w if e4 else low;want=w.bit_count()
 elif job=='parity':v=[w,n] if e4 else low;want=w.bit_count()%2
 elif job=='testset':
  p=n//2;v=[w if e4 else low,p];want=[(w>>p)&1,w|(1<<p)]
 elif job=='membership':
  items=list(range(0,n,2))+[n-1];p=0 if control=='early' else n-3 if control=='miss' else n-1
  v=[sum(1<<i for i in items) if e4 else items,p];want=int(p in items)
 elif job=='reverse':v=[i%7+1 for i in range(n)];want=nested(list(reversed(v)))
 elif job=='max':v=[(3*i+1)%n for i in range(n)];want=max(v)
 elif job=='dot':xs=[i%7+1 for i in range(n)];ys=[i%5+1 for i in range(n)];v=[xs,ys];want=sum(a*b for a,b in zip(xs,ys))
 elif job=='lex':
  x=[1]+[i%2 for i in range(1,n)];y=x[:]
  if control!='equal':
   p=1 if control=='early' else n-1;x[p]=0;y[p]=1
  def pack(a):return sum(b<<(len(a)-i-1) for i,b in enumerate(a))
  v=[pack(x),pack(y)] if e4 else [x,y];want=0 if x<y else 1 if x==y else 2
 else:raise ValueError(job)
 return v,render(want)
def map_int_reversed(x):return list(map(int,reversed(str(x))))

def build(job,n,arm,control='base'):
 newer=arm=='B4';profile='a3b-pair' if arm=='A3' else 'a4-pair';defs=program(job,newer);pool={};by={}
 def intern(v):
  if type(v)==int:key=('N',v);raw=v
  else:ls=[intern(z) for z in v];key=('T',tuple(ls));raw=['tuple',ls]
  if key in by:return by[key]
  label='v'+str(len(pool));pool[label]=raw;by[key]=label;return label
 empty_label=intern([]);inputval,want=case(job,n,newer,control);input_label=intern(inputval)
 jsondefs={}
 for name,(params,expr) in defs.items():
  sites={}
  def rec(e,env):
   site='s'+str(len(sites));sites[site]=None;k=e[0]
   if k=='local':row=['local',env[e[1]]]
   elif k=='num':row=['literal',intern(e[1])]
   elif k=='prim':row=['prim',e[1],[rec(e[2],env),rec(e[3],env)]]
   elif k=='call':row=['call',e[1],[rec(a,env) for a in e[2]]]
   elif k=='tuple':row=['tuple',[rec(a,env) for a in e[1]]]
   elif k=='get':row=['get',rec(e[1],env),rec(e[2],env)]
   elif k=='length':row=['length',rec(e[1],env)]
   elif k=='let':row=['let',rec(e[2],env),rec(e[3],env|{e[1]:name+'.'+site})]
   elif k=='comparechoose':
    sub=rec(O('compare',e[1],e[2]),env)
    row=['case_of',sub,'order',[[j,rec(a,env)] for j,a in enumerate(e[3:])],None]
   else:raise ValueError(e)
   sites[site]=row;return site
  root=rec(expr,{a:name+'.'+a for a in params});jsondefs[name]={'parameters':params,'sites':sites,'root':root}
 name=f'{job}-{n}-{control}-{arm}'
 d={'batch':'dot599','start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':profile},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':input_label},'offered':['h'],'grant':{'W':10**9,'C':10**9},'declarations':[],'selection':['main',jsondefs['main']['root'],1],'builtin_pool':[],'program':{'entry':'main','definitions':jsondefs}}
 return d,want
def grid():
 for job in JOBS:
  for n in (4,8,16,32):
   for arm in ('A3','A4','B4'):yield job,n,arm,'base'
 for job,ctrl in [('membership','early'),('membership','miss'),('lex','early'),('lex','equal')]:
  for arm in ('A3','A4','B4'):yield job,32,arm,ctrl
def raw(d):return (json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode()
if __name__=='__main__':
 args=sys.argv[1:]
 if args and args[0]=='freeze':
  h=hashlib.sha256();count=0
  for v in grid():d,w=build(*v);h.update(raw(d));count+=1
  print(count,h.hexdigest())
 else:
  d,w=build(args[0],int(args[1]),args[2],args[3] if len(args)>3 else 'base');sys.stdout.buffer.write(raw(d))
