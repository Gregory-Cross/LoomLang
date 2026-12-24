"""Untrusted exact Gaussian elimination with row transform; certificates checked independently."""
from fractions import Fraction as F
from math import lcm,gcd
def find(n,B):
 m=len(B)
 if any(len(r)!=n+1 for r in B):raise ValueError('row width')
 R=[[F(a)for a in r]for r in B];Y=[[F(i==j)for j in range(m)]for i in range(m)]
 piv=[];k=0
 for j in range(n):
  p=next((i for i in range(k,m)if R[i][j]),None)
  if p is None:continue
  R[k],R[p]=R[p],R[k];Y[k],Y[p]=Y[p],Y[k]
  q=R[k][j];R[k]=[v/q for v in R[k]];Y[k]=[v/q for v in Y[k]]
  for i in range(m):
   if i==k:continue
   q=R[i][j]
   if q:
    R[i]=[a-q*b for a,b in zip(R[i],R[k])];Y[i]=[a-q*b for a,b in zip(Y[i],Y[k])]
  piv.append(j);k+=1
  if k==m:break
 for i in range(m):
  if not any(R[i][:n]) and R[i][n]:
   # normalize contradiction to 0=1; check does not need this normalization.
   return 2,[a/R[i][n]for a in Y[i]]
 x=[F(0)]*n
 for i,j in enumerate(piv):x[j]=R[i][n]
 return 1,x
def common(v):
 d=lcm(*(x.denominator for x in v));w=[int(x*d)for x in v]
 return w,d
def validate(n,B,tag,w,d):
 """Mathematical independent checker over exact integer dots (no solver calls)."""
 if d<=0 or any(len(r)!=n+1 for r in B):return 0
 if tag==1:
  if len(w)!=n:return 0
  return 1 if all(sum(a*c for a,c in zip(r[:n],w))==r[n]*d for r in B)else 0
 if tag==2:
  if len(w)!=len(B):return 0
  if any(sum(w[i]*B[i][j]for i in range(len(B)))for j in range(n)):return 0
  return 2 if sum(w[i]*B[i][n]for i in range(len(B)))else 0
 return 0
if __name__=='__main__':
 import json,sys
 q=json.load(open(sys.argv[1]))
 for x in q:
  c,v=find(x['n'],x['B']);w,d=common(v);assert validate(x['n'],x['B'],c,w,d)==c
  print(json.dumps(dict(id=x['id'],tag=c,w=w,d=d)))
