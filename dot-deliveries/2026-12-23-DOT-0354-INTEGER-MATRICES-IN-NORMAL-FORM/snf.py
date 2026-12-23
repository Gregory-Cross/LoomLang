"""Exact integer reference checker and planted constructive certificate generator."""
import random
def eye(n):return [[int(i==j) for j in range(n)] for i in range(n)]
def mul(A,B,m,n,k):return [[sum(A[i][h]*B[h][j] for h in range(n)) for j in range(k)] for i in range(m)]
def diag(m,n,ds):return [[ds[i] if i==j and i<len(ds) else 0 for j in range(n)] for i in range(m)]
def shape(A,m,n):return type(A)==list and len(A)==m and all(type(r)==list and len(r)==n and all(type(x)==int for x in r) for r in A)
def checks(c):
 m,n=c['m'],c['n'];A,D,U,Ui,V,Vi,B=(c[k] for k in ('A','D','U','Ui','V','Vi','B'));q=c['q'];t=min(m,n)
 shapes=all(shape(x,a,b) for x,a,b in ((A,m,n),(D,m,n),(B,m,n),(U,m,m),(Ui,m,m),(V,n,n),(Vi,n,n))) and type(q)==list and len(q)==max(0,t-1) and all(type(x)==int for x in q)
 if not shapes:return {'shape':False}
 ds=[D[i][i] for i in range(t)]
 return {'shape':True,'UA':mul(U,A,m,m,n)==B,'BV':mul(B,V,m,n,n)==D,'Uinv':mul(U,Ui,m,m,m)==eye(m),'Vinv':mul(V,Vi,n,n,n)==eye(n),'diagonal':all(i==j or D[i][j]==0 for i in range(m) for j in range(n)),'sign':all(a>=0 for a in ds),'divisions':all(q[i]>=0 and ds[i]*q[i]==ds[i+1] for i in range(t-1))}
def plant(m,n,ds,seed,steps=3):
 rng=random.Random(seed)
 # U and inverse updated with elementary row addition; V from same routine.
 def unimod(k):
  X,Y=eye(k),eye(k)
  if k:
   j=rng.randrange(k); X[j]=[-x for x in X[j]]
   for a in range(k):Y[a][j]*=-1
  for _ in range(steps):
   if k<2:break
   i,j=rng.sample(range(k),2);s=rng.choice([-1,1])
   X[i]=[a+s*b for a,b in zip(X[i],X[j])]
   for row in Y:row[j]-=s*row[i]
  return X,Y
 U,Ui=unimod(m);V,Vi=unimod(n);D=diag(m,n,ds)
 B=mul(D,Vi,m,n,n);A=mul(Ui,B,m,m,n)
 q=[b//a if a else 0 for a,b in zip(ds,ds[1:])]
 return dict(m=m,n=n,A=A,D=D,U=U,Ui=Ui,V=V,Vi=Vi,B=B,q=q)
def obstruction(A,b,y,g,q,t,r,m,n):
 return all(shape(x,a,c) for x,a,c in ((A,m,n),)) and len(b)==len(y)==m and len(q)==n and g>0 and 0<r<g and all(sum(y[i]*A[i][j] for i in range(m))==g*q[j] for j in range(n)) and sum(y[i]*b[i] for i in range(m))==g*t+r
