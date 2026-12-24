"""Frozen n=2..101 x100 typed certificate cases; native evaluator and independent trial division.
Never persist event records. Output public ending, paired spend, count, SHA256 only."""
import json, subprocess, sys, pathlib, runpy, resource, fcntl, hashlib, time, copy
from functools import lru_cache
root=pathlib.Path(sys.argv[1]); exe=pathlib.Path(sys.argv[2]); lock=pathlib.Path(sys.argv[3])
r=runpy.run_path(str(root/'examples/run.py'))
p=json.loads((root/'examples/08-prime-proof-tree/program.json').read_text())
leaf={'leaf':True}
def isprime(n):return n>=2 and all(n%d for d in range(2,n))
def factor(n):
 out=[]
 for q in range(2,n+1):
  k=0
  while n%q==0:n//=q;k+=1
  if k:out.append((q,k))
  if n==1:break
 return out
@lru_cache(None)
def cert(n):
 if n==2:return leaf
 if not isprime(n):return leaf
 fs=factor(n-1)
 g=next(g for g in range(2,n) if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q,k in fs))
 return dict(g=g,factors=[dict(q=q,k=k,t=(n-1)//q,proof=cert(q)) for q,k in fs])
def full(n,g):
 return dict(g=g,factors=[dict(q=q,k=k,t=(n-1)//q,proof=cert(q)) for q,k in factor(n-1)])
def valid(n,c):
 if c==leaf:return n==2
 if n<=2 or not 1<c['g']<n:return False
 g=c['g'];m=n-1;prev=acc=1
 for row in c['factors']:
  q,k,t=row['q'],row['k'],row['t']
  if not(prev<q<n and 0<k<=m and 0<t<=m and q*t==m and valid(q,row['proof']) and pow(g,t,n)!=1):return False
  acc*=q**k
  if acc>m:return False
  prev=q
 return bool(c['factors']) and acc==m and pow(g,m,n)==1
def cases(n):
 vals=[leaf, cert(n) if isprime(n) else full(n,2)]
 for g in range(2,min(n,12)):vals.append(full(n,g))
 c=copy.deepcopy(cert(n) if isprime(n) else full(n,2))
 if c!=leaf and c['factors']:
  for field in ('q','k','t'):
   k=copy.deepcopy(c);k['factors'][0][field]+=1; vals.append(k)
  k=copy.deepcopy(c);k['factors'][0]['proof']=leaf; vals.append(k)
  k=copy.deepcopy(c);k['factors']=k['factors'][:-1];vals.append(k)
  k=copy.deepcopy(c);k['factors']=k['factors'][::-1];vals.append(k)
 for j in range(100):vals.append(dict(g=n+j,factors=[dict(q=2,k=j,t=1,proof=leaf)]))
 seen=set();out=[]
 for c in vals:
  s=json.dumps(c,sort_keys=True)
  if s not in seen:out.append(c);seen.add(s)
  if len(out)==100:break
 assert len(out)==100
 return out
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<32,1<<32))
def run(p,n,c):
 x=dict(data=dict(question=dict(n=n,claim='prime'),evidence=dict(proof=c)),grant=dict(W=1000000,C=1000000))
 doc,b,_=r['make_start'](p,'prime',x)
 out=subprocess.run([str(exe),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=30,preexec_fn=cap)
 if out.returncode!=0 or out.stderr:return dict(status='abort',code=out.returncode,stdout_bytes=len(out.stdout),stderr_sha256=hashlib.sha256(out.stderr).hexdigest())
 end,paid,events=r['observe'](out.stdout,doc)
 return dict(status='returned' if 'result' in end else 'nonreturn',ending=end.get('result',next(iter(end))),paid=paid,events=events,bytes=len(out.stdout),sha256=hashlib.sha256(out.stdout).hexdigest())
faults=[
 ('leaf-test','prime','s27',['literal','true'],4,leaf),
 ('final-fermat','prime','s134',['literal','true'],4,full(4,2)),
 ('product-total','rows','s173',['literal','true'],15,dict(g=4,factors=[dict(q=2,k=1,t=7,proof=leaf)])),
 ('nonunity','rows','s140',['literal','true'],15,full(15,4)),
 ('child-recursion','rows','s130',['literal','true'],15,dict(g=4,factors=[dict(q=14,k=1,t=1,proof=leaf)]))]
if sys.argv[4]=='faults':
 for name,d,s,rep,n,c in faults:
  if len(sys.argv)>5 and sys.argv[5]!=name:continue
  mutant=copy.deepcopy(p);mutant['program']['definitions'][d]['sites'][s]=rep
  for label,program in [('healthy',p),('mutant',mutant)]:
   with open(lock,'w') as f:
    fcntl.flock(f,fcntl.LOCK_EX)
    a=run(program,n,c)
   print(json.dumps(dict(case=name,version=label,n=n,cert=c,oracle=isprime(n),**a)),flush=True)
else:
 # Each block of 16 independent inputs releases shared lock.
 first=int(sys.argv[4]);last=int(sys.argv[5])
 ids=list(range(first,last))
 if len(sys.argv)>6:
  done={json.loads(row)['i'] for row in pathlib.Path(sys.argv[6]).read_text().splitlines()}
  ids=[i*100+k for k in [1,0]+list(range(2,100)) for i in range(100) if first<=i*100+k<last and i*100+k not in done]
 for j in range(0,len(ids),16):
  with open(lock,'w') as f:
   fcntl.flock(f,fcntl.LOCK_EX)
   for i in ids[j:j+16]:
    n,k=divmod(i,100);n+=2;c=cases(n)[k]
    try:a=run(p,n,c)
    except subprocess.TimeoutExpired:a=dict(status='timeout')
    except Exception as e:a=dict(status='observer_error',error=type(e).__name__)
    print(json.dumps(dict(i=i,n=n,k=k,cert_sha256=hashlib.sha256(json.dumps(c,sort_keys=True).encode()).hexdigest(),oracle=isprime(n),expected_yes=valid(n,c),**a)),flush=True)
