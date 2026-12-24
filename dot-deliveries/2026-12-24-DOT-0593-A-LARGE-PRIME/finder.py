"""Deterministic mathematics experiment: construct complete Lucas certificates."""
import json,sys,time
def factor_small(x):
 out=[];q=2
 while q*q<=x:
  k=0
  while x%q==0:x//=q;k+=1
  if k:out.append((q,k))
  q+=1
 if x>1:out.append((x,1))
 return out
def find_g(n,fac):
 if n==2:return 1
 if pow(2,n-1,n)!=1:return None
 for g in range(2,min(n,257)):
  if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q,k in fac):return g
 return None
def certify(n,fac=None):
 if n==2:return {'leaf':True}
 if fac is None:fac=factor_small(n-1)
 g=find_g(n,fac)
 if g is None:return None
 rows=[]
 for q,k in fac:
  c=certify(q)
  if c is None:return None
  rows.append({'q':q,'k':k,'t':(n-1)//q,'proof':c})
 return {'g':g,'factors':rows}
def find(d):
 e=(10**(d-1)).bit_length()-10;attempts=0;started=time.monotonic()
 for k in range(1,4096,2):
  n=k*(1<<e)+1
  if len(str(n))!=d:continue
  attempts+=1
  c=certify(n,[(2,e),*factor_small(k)])
  if c is not None:return {'digits':d,'n':n,'k':k,'e':e,'attempts':attempts,'proof':c,'find_seconds':round(time.monotonic()-started,6)}
 return {'digits':d,'not_found':True,'attempts':attempts,'find_seconds':round(time.monotonic()-started,6)}
def check(n,c):
 if c=={'leaf':True}:return n==2
 if not isinstance(c,dict) or set(c)!= {'g','factors'} or type(n)!=int or n<=2:return False
 g=c['g'];r=c['factors'];prod=1;q0=1
 if not (type(g)==int and 1<g<n and type(r)==list and r and pow(g,n-1,n)==1):return False
 for row in r:
  if set(row)!= {'q','k','t','proof'}:return False
  q,k,t=row['q'],row['k'],row['t']
  if not (type(q)==type(k)==type(t)==int and q0<q<n and k>0 and q*t==n-1 and pow(g,t,n)!=1 and check(q,row['proof'])):return False
  prod*=q**k;q0=q
 return prod==n-1
if __name__=='__main__':
 ds=list(map(int,sys.argv[1:])) or [10,20,50,100,200]
 for d in ds:
  row=find(d)
  if 'proof' in row:assert check(row['n'],row['proof'])
  print(json.dumps(row),flush=True)
