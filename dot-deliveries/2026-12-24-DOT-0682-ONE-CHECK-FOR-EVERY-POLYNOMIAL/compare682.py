"""Finite mathematical certificate construction and checked arithmetic, ten frozen polynomials.
No search outside the listed public mathematics. Exact integer arithmetic; no external solver.
"""
from itertools import product,combinations
from pathlib import Path
import json,sys,math
PANEL=[([44100,0,1],11),([1,0,-10,0,1],5),([1,0,0,0,1],3),([2,0,0,0,1],3),([1,1,0,0,1],2),([2,0,0,0,0,1],3),([3,0,0,0,0,1],2),([2,0,0,0,0,0,1],5),([1,1,0,0,0,0,1],2),([3,0,0,0,0,0,1],5)]
def trim(a):
 a=list(a)
 while a and not a[-1]:a.pop()
 return a
def mod(a,p):return trim([x%p for x in a])
def mul(a,b,p=None):
 if not a or not b:return []
 c=[0]*(len(a)+len(b)-1)
 for i,x in enumerate(a):
  for j,y in enumerate(b):c[i+j]+=x*y
 return mod(c,p) if p else trim(c)
def mult(fs,p=None):
 a=[1]
 for b in fs:a=mul(a,b,p)
 return a
def rem(a,b,p=None):
 # b monic; repeated subtract leading coefficient times shifted b.
 a=list(a);assert b and b[-1]==1
 while len(a)>=len(b):
  v=a[-1];d=len(a)-len(b)
  for i,x in enumerate(b):a[i+d]-=v*x
  a=mod(a,p) if p else trim(a)
 return a
def quotient(a,b,p):
 a=mod(a,p);q=[0]*(len(a)-len(b)+1)
 while len(a)>=len(b):
  v=a[-1];n=len(a)-len(b);q[n]=v
  for i,x in enumerate(b):a[n+i]-=v*x
  a=mod(a,p)
 assert not a
 return mod(q,p)
def irreduc(f,p):
 count=0
 for k in range(1,(len(f)-1)//2+1):
  for t in product(range(p),repeat=k):
   g=[*t,1];count+=1
   if not rem(f,g,p):return False,count
 return True,count
def factor(f,p):
 for k in range(1,(len(f)-1)//2+1):
  for t in product(range(p),repeat=k):
   g=[*t,1]
   if not rem(f,g,p):return factor(g,p)+factor(quotient(f,g,p),p)
 return [mod(f,p)]
def lift(f,gs,p,a):
 hs=[list(g)for g in gs];m=p
 for _ in range(1,a):
  F=mult(hs);assert len(F)==len(f)
  D=[(x-y)//m for x,y in zip(f,F)]
  assert all((x-y)%m==0 for x,y in zip(f,F))
  ds=[]
  for i,g in enumerate(gs):
   w=mult([h for j,h in enumerate(gs)if j!=i],p)
   target=rem(mod(D,p),g,p)
   good=[list(t) for t in product(range(p),repeat=len(g)-1) if rem(mul(list(t),w,p),g,p)==target]
   assert len(good)==1
   ds.append(good[0])
  hs=[[h[j]+m*ds[i][j]for j in range(len(h)-1)]+[1] for i,h in enumerate(hs)]
  m*=p;assert mult(hs,m)==mod(f,m)
 return hs
def center(a,M):return [x if 2*x<=M else x-M for x in a]
def check(f,p,a,hs):
 n=len(f)-1;assert n>=2 and f[-1]==1
 assert p>=2 and all(p%i for i in range(2,p));assert a>0
 A=max(map(abs,f));H=(A+2)**(n//2);M=p**a;assert M>2*H
 assert hs and all(len(h)>=2 and h[-1]==1 and all(0<=x<M for x in h)for h in hs)
 assert mult(hs,M)==mod(f,M)
 gs=[mod(h,p)for h in hs]
 assert len({tuple(g)for g in gs})==len(gs)
 candidate_checks=0
 for g in gs:
  b,c=irreduc(g,p);assert b;candidate_checks+=c
 rows=[];answer=True
 for k in range(1,len(hs)):
  for subset in combinations(range(len(hs)),k):
   dg=sum(len(hs[i])-1 for i in subset)
   if 2*dg>n:continue
   g=center(mult([hs[i]for i in subset],M),M)
   if any(abs(x)>H for x in g):reason='outside coefficient bound';r=[]
   else:
    r=rem(f,g);reason='nonzero integer remainder' if r else 'true factor';answer&=bool(r)
   rows.append(dict(subset=list(subset),degree=dg,coefficients=g,reason=reason,remainder=r))
 return dict(answer=answer,A=A,H=H,M=M,irreducibility_trial_count=candidate_checks,groups=rows)
def main():
 out=[]
 for i,(f,p)in enumerate(PANEL,1):
  n=len(f)-1;A=max(map(abs,f));H=(A+2)**(n//2);M=p;a=1
  while M<=2*H:M*=p;a+=1
  gs=factor(f,p);assert len({tuple(g)for g in gs})==len(gs)
  hs=lift(f,gs,p,a)
  v=check(f,p,a,hs)
  oldH=(A+2)**n
  data=dict(name=f'p{i:02d}',f=f,p=p,a=a,base_factors=gs,lifts=hs,original_grid=sum((2*oldH+1)**k for k in range(1,n//2+1)),degree_grid=sum((2*(A+2)**k+1)**k for k in range(1,n//2+1)),evidence_natural_fields=2+sum(len(h)for h in hs),evidence_binary_digits=max(1,p.bit_length())+max(1,a.bit_length())+sum(max(1,x.bit_length()) for h in hs for x in h),**v)
  out.append(data)
  print(data['name'],n,A,oldH,data['original_grid'],data['degree_grid'],p,a,M, [len(g)-1 for g in gs],len(v['groups']),v['irreducibility_trial_count'],data['answer'])
 Path(sys.argv[1]).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__': main()
