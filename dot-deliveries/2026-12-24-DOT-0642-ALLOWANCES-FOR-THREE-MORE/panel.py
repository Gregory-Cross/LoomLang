import json,math
from pathlib import Path
def prime_cert(n):
 if n==2:return {'leaf':True}
 z=n-1;f=[]
 for q in range(2,z+1):
  k=0
  while z%q==0:k+=1;z//=q
  if k:f.append(dict(q=q,k=k,t=(n-1)//q,proof=prime_cert(q)))
  if z==1:break
 g=next(g for g in range(2,n)if pow(g,n-1,n)==1 and all(pow(g,r['t'],n)!=1 for r in f))
 return dict(question=dict(n=n,claim='prime'),evidence=dict(proof=dict(g=g,factors=f)))
def cert(n):
 r=prime_cert(n)
 if n==2:return dict(question=dict(n=n,claim='prime'),evidence=dict(proof=r))
 return r
# fix recursive shape: prime_cert children only extract proof
def proof(n):
 if n==2:return {'leaf':True}
 z=n-1;f=[]
 for q in range(2,n):
  k=0
  while z%q==0:k+=1;z//=q
  if k:f.append(dict(q=q,k=k,t=(n-1)//q,proof=proof(q)))
  if z==1:break
 g=next(g for g in range(2,n)if pow(g,n-1,n)==1 and all(pow(g,r['t'],n)!=1 for r in f))
 return dict(g=g,factors=f)
def prime(n):return dict(question=dict(n=n,claim='prime'),evidence=dict(proof=proof(n)))
def pell(d):
 a0=math.isqrt(d);m,q,a=0,1,a0;per=[];pm,p=0,1;qm,v=1,0
 while True:
  pm,p=p,a*p+pm;qm,v=v,a*v+qm
  m=q*a-m;q=(d-m*m)//q;a=(a0+m)//q;per.append([m,q,a])
  if (m,q,a)==(a0,1,2*a0):break
 if len(per)%2:p,v=2*p*p+1,2*p*v
 return dict(question=dict(d=d,claim='plus',x=p,y=v),evidence=dict(a0=a0,period=per))
def poly(n,s=0):
 # x^n+2; shifted inputs are (x-1)^n+2, so f(x+1)=x^n+2
 a=[0]*(n+1);a[0]=2;a[-1]=1
 if s:a=[math.comb(n,k)*(-1)**(n-k)for k in range(n+1)];a[0]+=2
 return dict(question=dict(coefficients=a,claim='eisenstein'),evidence=dict(prime=2,shift=s))
if __name__=='__main__':
 rows=[]
 for num,fn,ns in [('08',prime,[2,3,5,7,11]),('10',pell,[2,3,6,7,13]),('12',poly,[2,3,4,5,6]),('12',lambda n:poly(n,1),[2,3,4,5,6])]:
  for n in ns:
   d=fn(n);rows.append(dict(number=num,id=f'{num}-{n}'+('-shift1'if num=='12'and d['evidence']['shift'] else ''),data=d,expected=True))
 for num,fn,n in [('08',prime,7),('10',pell,13),('12',poly,6)]:
  d=fn(n)
  if num=='08':d['evidence']['proof']['factors'][0]['t']=2
  if num=='10':d['evidence']['period'][0][0]=2
  if num=='12':d['question']['coefficients'][1]=1
  rows.append(dict(number=num,id=num+'-contrast',data=d,expected=False))
 Path(__file__).with_name('PANEL.json').write_text(json.dumps(rows,indent=2)+'\n')
