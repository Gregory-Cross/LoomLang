"""Frozen exact-size fixture generator, independent oracle and paid-model runner."""
import checker as S, json, math, time,sys,pathlib,resource,hashlib,copy,collections
D=pathlib.Path(__file__).resolve().parent
MAX=1<<22
# Deterministic generation. Pocklington witnesses only; no external factor/prime service.
def witness(n,q,k):
 if n-1!=q*k or q*q<=n:return None
 for a in range(2, min(20,n)):
  if pow(a,n-1,n)==1 and math.gcd(pow(a,k,n)-1,n)==1:return a
def chain():
 q=2;r=[];attempt=[]
 for n in (3,7,43):
  k=(n-1)//q;a=witness(n,q,k);assert a
  r.append([n,k,a]);attempt.append([n,1]);q=n
 out={}
 for d in (3,5,9,17,33,50,100,200):
  target=(6 if d==100 else 1 if d==200 else 9 if d==50 else 5)*10**(d-1);k=(target-1+q-1)//q;k+=(k%2)
  for j in range(20000):
   n=(k+2*j)*q+1
   if len(str(n))!=d or q*q<=n:raise ValueError(('digit/size bound',d,n,q))
   a=witness(n,q,k+2*j)
   if a is not None:break
  else:raise ValueError(('search cap',d))
  r.append([n,k+2*j,a]);attempt.append([n,j+1]);q=n
  if d in (50,100,200):out[d]=[copy.deepcopy(r),n]
 return out,attempt
def pack(row):
 return sum(v*MAX**i for i,v in enumerate(row))
def matrix(n):
 if n==2:
  d=json.loads((D/'READER-CASES.json').read_text());return [d['A'],d['B'],d['candidate_L'],d['Bp']]
 a=[[((i+3)*(k+7)+i*i+2*k)%256 for k in range(n)] for i in range(n)]
 b=[[((k+5)*(j+1)+k*k+3*j)%256 for j in range(n)] for k in range(n)]
 c=[[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]
 return [a,b,c,list(map(pack,b))]
def poly():
 u=[(9*i+7)%256 for i in range(32)];v=[(i*i+3)%256 for i in range(32)]
 w=[sum(u[i]*v[k-i] for i in range(32) if 0<=k-i<32) for k in range(63)]
 return [u,v,w]
def graph(n):
 cs=[sum(1<<i for i in range(n)if i%3==k) for k in range(3)]
 mask=(1<<n)-1
 return [[mask^cs[i%3] for i in range(n)],*cs]
def oracle_prime(v):
 rows,target=v;q=2
 for n,k,a in rows:
  # Derive gcd from independent built-in modular arithmetic, not candidate recursion.
  if not(q*q>n and k>0 and n==q*k+1 and 1<a<n and pow(a,n-1,n)==1 and math.gcd(pow(a,k,n)-1,n)==1):return 0
  q=n
 return int(q==target)
def oracle(kind,v):
 if kind=='prime':return oracle_prime(v)
 if kind=='factor':return int(v[0]==v[1]*v[2] and oracle_prime([v[3],v[1]]) and oracle_prime([v[4],v[2]]))
 if kind=='matrix':
  a,b,c,bp=v;n=len(a);return int(0<n<=32 and all(len(i)==n for i in (b,c,bp)) and all(len(r)==n and all(type(x)==int and 0<=x<256 for x in r) for m in(a,b)for r in m)and all(len(r)==n and all(type(x)==int and 0<=x<MAX for x in r)for r in c)and bp==list(map(pack,b))and all(c[i][j]==sum(a[i][k]*b[k][j]for k in range(n))for i in range(n)for j in range(n)))
 if kind=='poly':
  u,vv,w=v;return int(len(u)==len(vv)==32 and len(w)==63 and all(w[k]==sum(u[i]*vv[k-i]for i in range(32)if 0<=k-i<32)for k in range(63)))
 if kind=='graph':
  rows,*cs=v;n=len(rows)
  labels=[[c for c in range(3) if cs[c]>>i&1]for i in range(n)]
  return int(all(len(l)==1 for l in labels) and all(0<=x<2**n for x in rows+cs)and all(labels[i]!=labels[j]for i in range(n)for j in range(n) if rows[i]>>j&1))
def fixtures():
 primes,attempt=chain();print('chain trial counts',[(len(str(n)),a)for n,a in attempt],flush=True)
 cases=[]
 def add(name,kind,data,bad):
  assert oracle(kind,data)==1 and oracle(kind,bad)==0
  cases.extend([dict(name=name,kind=kind,expected=1,data=data),dict(name=name+'-wrong',kind=kind,expected=0,data=bad)])
 for n,v in primes.items():
  bad=copy.deepcopy(v);bad[-1]+=1
  add('prime'+str(n),'prime',v,bad)
 v=[primes[50][1]*primes[100][1],primes[50][1],primes[100][1],primes[50][0],primes[100][0]];w=copy.deepcopy(v);w[0]+=1
 add('factor150','factor',v,w)
 for n in (2,8,32):
  v=matrix(n);w=copy.deepcopy(v);w[2][-1][-1]+=1;add('matrix'+str(n),'matrix',v,w)
 v=poly();w=copy.deepcopy(v);w[2][-1]+=1;add('poly31','poly',v,w)
 for n in (12,60):
  v=graph(n);w=copy.deepcopy(v);w[1]^=1;add('color'+str(n),'graph',v,w)
 return cases,attempt
def build(case,profile):
 P=S.Program(profile);P.common();k=case['kind'];v=case['data']
 {'prime':P.prime,'factor':P.factor,'matrix':lambda:P.matrix(len(v[0])),'poly':P.poly,'graph':lambda:P.graph(len(v[0]))}[k]()
 return P.document(v,case['name']+'-'+profile)
def run():
 sys.setrecursionlimit(30000);resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
 cases,attempt=fixtures()
 (D/'CERTIFICATES.json').write_bytes(S.enc(dict(cases=cases,attempts=attempt)))
 d=D/'starts';d.mkdir(exist_ok=True)
 # E3 panel all same small/medium arithmetic except 100/200 prime and 150 digit factor:
 # explicit event/time budget, no native claim even if complete.
 e3small={'matrix2','matrix8','poly31','color12','color60','prime50'}
 with (D/'RESULTS.jsonl').open('w',buffering=1)as out:
  for case in cases:
   for profile in ('a4-pair','a3b-pair'):
    if profile=='a3b-pair'and case['name'].removesuffix('-wrong') not in e3small:
     r=dict(name=case['name'],profile=profile,status='NOT RUN',why='predeclared E3 panel scope');out.write(S.enc(r).decode());continue
    doc=build(case,profile)
    r=S.Model(doc,cap=2_000_000,secs=20).run();r.update(name=case['name'],kind=case['kind'],profile=profile,expected=case['expected'],match=r['status']=='RETURN'and r['result']==case['expected'])
    if r['status']=='RETURN':
     assert r['match'],r
     doc['grant']={'W':r['W'],'C':r['C']}
    raw=S.enc(doc);f=d/(doc['start']+'.json');f.write_bytes(raw)
    r.update(start_sha256=hashlib.sha256(raw).hexdigest(),start_bytes=len(raw));out.write(S.enc(r).decode())
    print(case['name'],profile,r['status'],r.get('W'),r.get('C'),r.get('events'),r.get('elapsed_s'),flush=True)
if __name__=='__main__':run()
