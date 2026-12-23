import pathlib, sys,copy,json,math,hashlib
q=pathlib.Path(__file__).resolve().parent.parent
base=next((q/'inputs/dot-deliveries').glob('*0435*'))
sys.path.insert(0,str(base))
import checker as S
import run as R
d=q/'generated';d.mkdir(exist_ok=True)
meta=[]
def emit(name,p,data):
 doc=p.document(data,name);doc['batch']='DOT0458'
 raw=S.enc(doc);(d/(name+'.json')).write_bytes(raw)
 meta.append(dict(name=name,start_sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
def emit_old(name,p,data):
 emit(name,p,data)
primes,_=R.chain()
rows,qq=primes[200]
k=(10**299-1+qq-1)//qq;k+=k%2
for j in range(20000):
 n=(k+2*j)*qq+1
 a=R.witness(n,qq,k+2*j)
 if a:
  fresh=[copy.deepcopy(rows)+[[n,k+2*j,a]],n]
  assert len(str(n))==300 and R.oracle_prime(fresh)
  p=S.Program('a4-pair');p.prime();emit('prime300',p,fresh);break
else: print('prime300 no witness')
x,y=primes[100],primes[200]
v=[x[1]*y[1],x[1],y[1],x[0],y[0]];assert R.oracle('factor',v)
p=S.Program('a4-pair');p.factor();emit('factor300',p,v)
def replace(t,old,new):
 if isinstance(t,tuple):return tuple(replace(x,old,new) for x in t)
 return new if type(t)==int and t==old else t
for n in (96,128):
 a=[[((i+3)*(k+7)+i*i+2*k)%128 for k in range(n)]for i in range(n)]
 b=[[((k+5)*(j+1)+k*k+3*j)%128 for j in range(n)]for k in range(n)]
 c=[[sum(x*y for x,y in zip(row,col))for col in zip(*b)]for row in a]
 assert n*127**2<2**22 and max(map(max,c))<2**22
 p=S.Program('a4-pair');p.matrix(n)
 p.defs={k:(params,replace(body,256,128))for k,(params,body)in p.defs.items()}
 emit('matrix'+str(n),p,[a,b,c,list(map(R.pack,b))])
for n,bound in ((128,128),(256,64)):
 u=[(9*i+7)%bound for i in range(n)];v=[(i*i+3)%bound for i in range(n)]
 w=[sum(u[i]*v[k-i]for i in range(n)if 0<=k-i<n)for k in range(2*n-1)]
 assert n*(bound-1)**2<2**22 and max(w)<2**22
 p=S.Program('a4-pair');p.packs();a=S.V('a');x,y,z=(S.G(a,S.L(i))for i in range(3))
 p.d('entrypoint','a',S.All(S.C('bounded',x,S.L(n),S.L(bound)),S.C('bounded',y,S.L(n),S.L(bound)),S.C('bounded',z,S.L(2*n-1),S.L(2**22)),S.Eq(S.C('pack',z),p.m(S.C('pack',x),S.C('pack',y)))))
 emit('poly'+str(n-1),p,[u,v,w])
for n in (120,240,480):
 v=R.graph(n);assert R.oracle('graph',v)
 p=S.Program('a4-pair');p.graph(n);emit('color'+str(n),p,v)
# import bound 0444 file, its import of checker resolves from the explicit bound 0435 path above
sys.path.insert(0,str(next((q/'inputs/dot-deliveries').glob('*0444*'))))
import types
peerfile=next((q/'inputs/dot-deliveries').glob('*0444*'))/'candidate.py'
peer=types.ModuleType('candidate');peer.__file__=str(peerfile)
# Prior peer script assumes a sibling input layout. Already loaded the exact bound checker above.
src=peerfile.read_text().replace("sys.path.insert(0,str(next((PARENT/'inputs/dot-deliveries').glob('*0435*'))))","# exact checker loaded explicitly above")
exec(compile(src,str(peerfile),'exec'),peer.__dict__)
make=peer.make
for n in (500,1000,2000):
 for kind,r in [('check_sqrt2',2),('check_phi',5)]:
  s=1<<(4*(n+12));z=math.isqrt(r*s*s);assert z*z<=r*s*s<(z+1)**2
  emit(kind+str(n),make(kind),[s,10**n,z,z+1])
(d/'MANIFEST.json').write_text(json.dumps(meta,indent=2)+'\n')
print('generated',len(meta))
