"""Generate ordinary E4 graph library, no new primitive. Mathematical input only."""
import json,hashlib,sys
from pathlib import Path
V=lambda x:('var',x)
N=lambda x:('nat',x)
P=lambda o,a,b:('prim',o,a,b)
C=lambda f,*a:('call',f,*a)
L=lambda v,a,b:('let',v,a,b)
G=lambda t,i:('get',t,N(i))
T=lambda *a:('tuple',*a)
S=lambda tag,v:('case','signed',tag,v)
Q=lambda choice,tag:('literal_case',choice,tag)
B=lambda a,b,tag,yes,no:('choose',P('compare',a,b),'order',[(tag,None,yes)],no)
Z=lambda a,yes,no:B(a,N(0),1,yes,no)
LT=lambda a,b,yes,no:B(a,b,0,yes,no)
Y=lambda x,p,n:('choose',x,'signed',[(0,'a',p),(1,'a',n)],None)
def signs(p,n):return ('choose',V('y'),'signed',[(0,'b',p),(1,'b',n)],None)
def add(a,b):return P('add',a,b)
def sub(a,b):return P('sub',a,b)
def mul(a,b):return P('mul',a,b)
def cmp(a,b):return P('compare',a,b)
a,b,x,y=map(V,['a','b','x','y'])
d=V('d');q,r=V('q'),V('r');qr=V('qr')
LIB=[]
def D(name,args,body):LIB.append((name,args,body))
D('fromNat',['n'],S(0,V('n')))
D('negative',['n'],Z(V('n'),S(0,N(0)),S(1,V('n'))))
D('negate',['x'],Y(x,C('negative',a),C('fromNat',a)))
D('abs',['x'],Y(x,a,a))
D('difference',['a','b'],LT(a,b,C('negative',sub(b,a)),C('fromNat',sub(a,b))))
D('add',['x','y'],Y(x,signs(C('fromNat',add(a,b)),C('difference',a,b)),signs(C('difference',b,a),C('negative',add(a,b)))))
D('subtract',['x','y'],C('add',x,C('negate',y)))
D('multiply',['x','y'],Y(x,signs(C('fromNat',mul(a,b)),C('negative',mul(a,b))),signs(C('negative',mul(a,b)),C('fromNat',mul(a,b)))))
D('compare',['x','y'],Y(x,signs(cmp(a,b),Q('order',2)),signs(Q('order',0),cmp(b,a))))
def with_qr(body):
 return L('qr',P('divmod',a,d),L('q',G(qr,0),L('r',G(qr,1),body)))
D('dividePositive',['x','d'],Y(x,with_qr(T(C('fromNat',q),r)),with_qr(Z(r,T(C('negative',q),N(0)),T(C('negative',add(q,N(1))),sub(d,r))))))
OPS=['fromNat','negate','abs','add','subtract','multiply','compare','dividePositive']
def driver(plain):
 def op(i):
  if i==0:return x if plain else C('fromNat',x)
  if i==1:return sub(N(0),x) if plain else C('negate',x)
  if i==2:return x if plain else C('abs',x)
  if i<7:return P({'add':'add','subtract':'sub','multiply':'mul','compare':'compare'}[OPS[i]],x,y) if plain else C(OPS[i],x,y)
  return Z(y,Q('option',0),P('divmod',x,y) if plain else C('dividePositive',x,y))
 body=op(7)
 for i in reversed(range(7)):body=B(V('op'),N(i),1,op(i),body)
 return [('main',['input'],L('op',G(V('input'),0),L('x',G(V('input'),1),L('y',G(V('input'),2),body))))]
def determinant(after):
 p=V('p');q=V('q');z=V('m')
 body=C('subtract',C('fromNat',p),C('fromNat',q)) if after else LT(p,q,S(1,sub(q,p)),S(0,sub(p,q)))
 return [('main',['m'],L('p',mul(G(z,0),G(z,3)),L('q',mul(G(z,1),G(z,2)),body)))]
def graph(defs,entry='main'):
 pool={};memo={};declarations=[['signed',2]]
 def val(v):
  if v in memo:return memo[v]
  name='v'+str(len(memo));memo[v]=name
  if type(v)is int:raw=v
  elif v[0]=='litcase':raw=['case',v[1],dict(signed=2,option=2,order=3,truth=2)[v[1]],v[2],val(('tuple',()))]
  else:assert v==('tuple',());raw=['tuple',[]]
  pool[name]=raw;return name
 result={}
 for f,args,body in defs:
  sites={}
  def go(e,env):
   s='s'+str(len(sites));sites[s]=None;kind=e[0];child=lambda a:go(a,env)
   if kind=='var':v=['local',f+'.'+env[e[1]]]
   elif kind=='nat':v=['literal',val(e[1])]
   elif kind=='literal_case':v=['literal',val(('litcase',e[1],e[2]))]
   elif kind=='prim':v=['prim',e[1],[child(e[2]),child(e[3])]]
   elif kind=='call':v=['call',e[1],[child(a) for a in e[2:]]]
   elif kind=='let':v=['let',child(e[2]),go(e[3],{**env,e[1]:s})]
   elif kind=='get':v=['get',child(e[1]),child(e[2])]
   elif kind=='tuple':v=['tuple',[child(a) for a in e[1:]]]
   elif kind=='case':v=['case',e[1],e[2],child(e[3])]
   elif kind=='choose':
    sub=child(e[1]);arms=[]
    for i,(tag,binder,body) in enumerate(e[3]):
     venv={**env,binder:s+'.b'+str(i)} if binder else env
     arms.append([tag,go(body,venv)])
    v=['case_of',sub,e[2],arms,None if e[4] is None else child(e[4])]
   else:raise ValueError(e)
   sites[s]=v;return s
  root=go(body,{a:a for a in args});result[f]={'parameters':args,'root':root,'sites':sites}
 return dict(program=dict(entry=entry,definitions=result),pool=pool,declarations=declarations,builtin_pool=[])
# build private public data starts by interning typed values without aliases
def signed(n):return ('case','signed',0 if n>=0 else 1,abs(n))
def start(p,name,data):
 p=json.loads(json.dumps(p));pool=p['pool'];decoded={};memo={}
 def dec(k):
  if k in decoded:return decoded[k]
  x=pool[k]
  if type(x)is int:v=x
  elif x[0]=='tuple':v=('tuple',*(dec(i)for i in x[1]))
  elif x[0]=='case':v=('case',x[1],x[3],dec(x[4]))
  else:raise ValueError(x)
  decoded[k]=v;return v
 for k in pool:
  v=dec(k);assert v not in memo;memo[v]=k
 def install(v):
  if v in memo:return memo[v]
  k='data'+str(len(memo));assert k not in pool;memo[v]=k
  if type(v)is int:raw=v
  elif v[0]=='tuple':raw=['tuple',[install(x)for x in v[1:]]]
  elif v[0]=='case':raw=['case',v[1],dict(signed=2,option=2,order=3,truth=2)[v[1]],v[2],install(v[3])]
  else:raise ValueError(v)
  pool[k]=raw;return k
 label=install(data);e=p['program']['entry']
 return dict(batch='signed641',start=name,context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'input':label},offered=['input'],grant={'W':10**8,'C':10**7},declarations=p['declarations'],program=p['program'],selection=[e,'entry',1],builtin_pool=p['builtin_pool'])
def main(out):
 out.mkdir()
 for arm,defs in [('library',LIB),('signed',driver(False)+LIB),('plain',driver(True)),('det-before',determinant(False)),('det-after',determinant(True)+LIB)]:
  p=graph(defs,entry='fromNat' if arm=='library' else 'main')
  (out/(arm+'.json')).write_text(json.dumps(p,ensure_ascii=False,separators=(',',':'))+'\n')
  print(arm,len(defs),sum(len(d['sites'])for d in p['program']['definitions'].values()))
if __name__=='__main__':main(Path(sys.argv[1]))
