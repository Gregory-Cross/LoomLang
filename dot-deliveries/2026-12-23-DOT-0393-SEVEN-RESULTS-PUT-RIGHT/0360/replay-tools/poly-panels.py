"""0360 old/new complete graph replay without unbound 0342 generator/helper; safe AST literal decoding of peer test expressions."""
from common import *
import ast,itertools,math
D=P/'0360';sys.path.insert(0,str(D));import mathcheck as mc
DOC=json.load(open(D/'PROGRAM.json'));PROGRAM=DOC['program']
def zr(n):return Case('zrow',0,n)if n>=0 else Case('zrow',1,-n-1)
def linked(x):
 r=()
 for a in reversed(x):r=(a,r)
 return r
def poly(x):return linked(list(map(zr,x)))
def cert(f,k,*a):
 if k=='fac':c=Case('claim',0,(poly(a[0]),poly(a[1])))
 elif k=='eis':c=Case('claim',1,tuple(a))
 elif k=='mod':c=Case('claim',2,linked([(p,linked([linked(f)for f in fs]))for p,fs in a[0]]))
 else:raise ValueError(k)
 return poly(f),c

def readexpr(s):
 funcs={'cert':cert,'zr':zr,'poly':poly,'linked':linked,'Case':Case}
 def e(x):
  if type(x)is ast.Constant and type(x.value)in(int,str):return x.value
  if type(x)is ast.UnaryOp and isinstance(x.op,ast.USub):return -e(x.operand)
  if type(x)is ast.Tuple:return tuple(e(z)for z in x.elts)
  if type(x)is ast.List:return [e(z)for z in x.elts]
  if type(x)is ast.BinOp and isinstance(x.op,ast.Add):return e(x.left)+e(x.right)
  if type(x)is ast.Call and type(x.func)is ast.Name and x.func.id in funcs and not x.keywords:return funcs[x.func.id](*(e(z)for z in x.args))
  raise ValueError(ast.dump(x))
 return e(ast.parse(s,mode='eval').body)
def value(c):
 k=c['kind'];return cert(c['f'],'fac',c['a'],c['b'])if k=='factor'else cert(c['f'],'eis',c['p'],c['shift'])if k=='eisenstein'else cert(c['f'],'mod',[(r['p'],r['factors'])for r in c['rows']])
def pack(x):
 if type(x)is int:return x
 if type(x)is tuple:return [pack(z)for z in x]
 if isinstance(x,Case):return {'case':[x.ch,x.j,pack(x.v)]}
 raise TypeError(x)
def start(x,key):return doc(PROGRAM,x,key,DOC['declarations'],DOC['pool'],DOC['builtin_pool'])
def rows():
 a=json.load(open(D/'POLYNOMIALS.json'))+list(map(json.loads,(D/'WRONG.jsonl').open()))+list(map(json.loads,(D/'REDUCIBLE-WRONG.jsonl').open()))
 p={x['id']:x for f in ('MODEL.jsonl','REDUCIBLE-MODEL.jsonl')for x in map(json.loads,(D/f).open())}
 out=[]
 for r in a:
  q=p[r['id']];out.append(dict(key=r['id'],input=pack(value(r['cert'])),cohort='old',expected=q))
 for r in json.load(open(D/'added-inputs.json')):out.append(dict(key=r['id'],input=pack(readexpr(r['value'])),cohort='new',expected=r['tag']))
 return out

def guardlist():
 out=[]
 for n,d in PROGRAM['definitions'].items():
  s=d['sites']
  for k,a in s.items():
   if a[0]=='case_of'and a[2]=='order':
    good=[i for i,b in a[3]if s[b]!=['literal','zero']]
    if len(good)==1:out.append((n,k,good[0]))
 return out

def disc(f):
 # Resultant Sylvester matrix via fraction-free Bareiss. For monic degree4 factor sign +1.
 a=list(reversed(f));b=list(reversed([i*f[i]for i in range(1,len(f))]));n=len(a)-1;m=len(b)-1;N=n+m;M=[]
 for i in range(m):M.append([0]*i+a+[0]*(N-i-len(a)))
 for i in range(n):M.append([0]*i+b+[0]*(N-i-len(b)))
 prev=1;sign=1
 for i in range(N-1):
  if not M[i][i]:
   j=next((j for j in range(i+1,N)if M[j][i]),None)
   if j is None:return 0
   M[i],M[j]=M[j],M[i];sign=-sign
  piv=M[i][i]
  for j in range(i+1,N):
   for k in range(i+1,N):q,r=divmod(M[j][k]*piv-M[j][i]*M[i][k],prev);assert r==0;M[j][k]=q
  prev=piv
 return sign*M[-1][-1]
def math():
 G=[1,0,-7,3,1];F=[1,0,5,3,1];Q=[1,0,-1,0,1];assert disc(G)==183**2==33489 and mc.irred(mc.mod(F,7),7)
 vals=[]
 for p in (2,3,5,7):
  factors=[]
  for a in itertools.product(range(p),repeat=2):
   x=list(a)+[1]
   for b in itertools.product(range(p),repeat=2):
    y=list(b)+[1]
    if mc.mod(mc.mul(x,y),p)==mc.mod(Q,p) and mc.irred(x,p)and mc.irred(y,p):factors=[x,y];break
   if factors:break
  assert factors and mc.degrees(factors)=={0,2,4};assert not any(mc.check(dict(f=Q,kind='eisenstein',p=p,shift=s))for s in (0,1));vals.append(dict(p=p,Q_factors=factors,G_irreducible=mc.irred(mc.mod(G,p),p),G_eis=[mc.check(dict(f=G,kind='eisenstein',p=p,shift=s))for s in (0,1)]))
 assert all(not r['G_irreducible']and not any(r['G_eis'])for r in vals)
 (D/'R1-MATH-CONTROLS.json').write_bytes(enc(dict(discriminant_G=disc(G),F_mod7_irreducible=True,per_prime=vals,Q_irreducible_over_Q='no ±1 root; monic quadratic factors constant terms ±1 equal and opposite x coefficients; a²=3 or −1 impossible')))

def model():
 math();G=guardlist();X=rows();(D/'R1-GUARD-LIST.json').write_bytes(enc(G));old={};new={};capped=[];np=[];tests=0
 with (D/'R1-MODEL-REPLAY.jsonl').open('x',buffering=1)as out:
  # Run old/new healthy; for each guard mutation that is reached with non-good tag, seek one witness in each cohort.
  for i,r in enumerate(X):
   d=start(decode_packed(r['input']),r['key']);a,m=modeled(d,trace=True,timeout_s=4);expected=r['expected'];yes=isinstance(a.get('result'),str)and a['result'].startswith('answer.')
   if r['cohort']=='old':
    ok=a['status']=='RETURN' and str(a['result'])==str(expected.get('shown')) and all(a[k]==expected[k]for k in ('W','C','E'))
   else:ok=a['status']=='RETURN'and (a['result']==f'answer.{expected}(⟨⟩)'if expected is not None else not yes)
   a.update(key=r['key'],cohort=r['cohort'],agreement=ok);out.write(enc(a).decode())
   if ok:np.append(dict(key=r['key'],input=r['input'],cohort=r['cohort'],expected=a))
   if not ok:continue
   dest=old if r['cohort']=='old'else new
   for n,s,arm in G:
    k=(n,s,arm)
    if k in dest or k[:2]not in m.reached or m.reached[k[:2]]=={arm}:continue
    b,_=modeled(d,(n,s,'arm',arm),timeout_s=.5);tests+=1
    if b['status']=='CAP':capped.append(dict(key=r['key'],guard=k,cohort=r['cohort'],reason=b['reason']));continue
    if b.get('result')!=a['result']and b['status']=='RETURN':dest[k]=dict(key=r['key'],before=a['result'],after=b['result'],meter=[b['W'],b['C'],b['E']],input=r['input'])
   if (i+1)%25==0:print('model',i+1,'/',len(X),'old',len(old),'new',len(new),'mutant_tests',tests,flush=True)
 (D/'R1-ADDED-MUTATIONS.json').write_bytes(enc(dict(guard_population=len(G),old=[dict(guard=k,**v)for k,v in old.items()],added=[dict(guard=k,**v)for k,v in new.items()],added_only=[k for k in new if k not in old],unwitnessed=[k for k in G if k not in old and k not in new],capped=capped,tests=tests)))
 (D/'R1-NATIVE-PLAN.jsonl').write_bytes(b''.join(enc(r)for r in np));print('complete',len(X),'old',len(old),'new',len(new),'added-only',len(set(new)-set(old)),'all',len(set(old)|set(new)),'caps',len(capped),flush=True)

def native_replay():
 rows=list(map(json.loads,(D/'R1-NATIVE-PLAN.jsonl').open()));f=D/'R1-NATIVE-REPLAY.jsonl';done=set(r['key']for r in map(json.loads,f.open()))if f.exists()else set()
 with f.open('a',buffering=1)as out:
  for i,r in enumerate(sorted(rows,key=lambda r:r['cohort']!='new')):
   if r['key']in done:continue
   d=start(decode_packed(r['input']),r['key']);m=r['expected'];d['grant']={'W':m['W'],'C':m['C']};a=native(d);a.update(key=r['key'],cohort=r['cohort'],match=a['status']=='RETURN'and all(a[k]==m[k]for k in ('result','W','C','E')));out.write(enc(a).decode())
   if (i+1)%20==0:print('native',i+1,'/',len(rows),flush=True);time.sleep(.02)
if __name__=='__main__':model()if sys.argv[1]=='model'else native_replay()
