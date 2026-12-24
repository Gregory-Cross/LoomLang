"""2000 each exact shelf AST unmetered interpreter vs independent contracts."""
import sys,pathlib,random,json,hashlib
root=pathlib.Path(sys.argv[1])
prior=next((root/'dot-deliveries').glob('*0547*'))
s=(prior/'ast_model.py').read_text()
# execute only definitions from bound exact interpreter (its old driver used __file__ sibling; no driver here)
exec(s[:s.index('# Reuse frozen generation')])
from functools import lru_cache
s=(prior/'panel.py').read_text();exec(s[s.index('leaf={'):s.index('def cap():')])
rng=random.Random(551)
truth=lambda x:case('truth',2,int(x))
def draw(i,limit=256):
 return [0,1,2,3,7,8,15,16,31,32,127,128,255,256][i%14] if i<100 else rng.randrange(limit+1)
def cases_for(d,i):
 x,y=draw(i),draw(i+3);n=max(2,draw(i+7));p=1+draw(i+4);y=max(y,p)
 if d=='addmod':
  a,b=x%n,y%n;return [a,b,n],(a+b)%n
 if d=='mulstep':return [x,y,p],(y%p,x*(y//p))
 if d=='mul':return [x,y],x*y
 if d=='mmstep':
  a=x%n;return [a,y,p,n],(y%p,a*(y//p)%n)
 if d=='mmul':
  a,b=x%n,y%n;return [a,b,n],a*b%n
 if d=='powstep':
  a=x%n;return [a,y,p,n],(y%p,pow(a,y//p,n))
 if d=='pow':
  a=x%n;return [a,y,n],pow(a,y,n)
 if d=='prod':
  lim=1+draw(i+7);acc=1+x%lim;q=2+draw(i+2)%11;k=y%16;v=acc*q**k
  return [lim,acc,q,k],v if v<=lim else 0
 if d in ('rows','prime','check'):
  n=2+i%100;c=cases(n)[(i//100)%100]
  if d=='prime':return [n,encode(c)],truth(valid(n,c))
  if d=='check':return [(n,case('claim',3,0,encode(c)))],case('prime',1,0) if valid(n,c) else truth(False)
  # rows own contract conditional on source domain and supplied child certificates; start at 0 or valid suffix prefix.
  g=2 if c==leaf else c['g'];g=max(2,min(g,n-1));n=max(3,n);m=n-1
  fs=[] if c==leaf else c['factors'];ix=0 if not fs else i%(len(fs)+1)
  acc=1;prev=1
  for a in fs[:ix]:
   # construct reachable-prefix style values, but even arbitrary positive acc tests suffix contract.
   acc=min(m,acc*a['q']**a['k']);prev=a['q']
  ok=True;tacc=acc;tprev=prev
  for a in fs[ix:]:
   q,k,t=a['q'],a['k'],a['t']
   if not(tprev<q<n and 0<k<=m and 0<t<=m and q*t==m and valid(q,a['proof']) and pow(g,t,n)!=1):ok=False;break
   tacc*=q**k;tprev=q
   if tacc>m:ok=False;break
  ok=ok and tacc==m
  v=tuple((a['q'],a['k'],a['t'],encode(a['proof'])) for a in fs)
  return [n,m,g,v,ix,prev,acc,len(fs)],truth(ok)
 if d=='power_demo':
  a=x%n;return [(a,y,n)],pow(a,y,n)
 raise ValueError(d)
for d in ['addmod','mulstep','mul','mmstep','mmul','powstep','pow','prod','rows','prime','check','power_demo']:
 h=hashlib.sha256()
 for i in range(2000):
  a,w=cases_for(d,i);v=call(prog,d,a)
  assert v==w,(d,i,a,v,w)
  h.update(json.dumps([i,a,w,v],separators=(',',':')).encode()+b'\n')
 print(json.dumps(dict(definition=d,passed=2000,sha256=h.hexdigest())),flush=True)
