"""Untrusted finite candidate producer for educational examples only."""
from itertools import product

def check(n,B,D,rels,tag,w,d):
 if D<=0 or d<=0 or len(rels)!=len(B) or any(len(r)!=n+1 for r in B) or any(r not in (0,1,2)for r in rels):return 0
 m=len(B)
 if tag==1 and len(w)==n:
  for row,rel in zip(B,rels):
   a=sum(a*b for a,b in zip(row[:-1],w));b=d*row[-1]
   if not [a<=b,a<b,a==b][rel]:return 0
  return 1
 if tag==2 and len(w)==m:
  if any(r!=2 and v<0 for r,v in zip(rels,w)):return 0
  if any(sum(v*row[j]for v,row in zip(w,B))!=0 for j in range(n)):return 0
  b=sum(v*row[-1]for v,row in zip(w,B));strict=any(r==1 and v>0 for r,v in zip(rels,w))
  return 2 if b<0 or (b==0 and strict)else 0
 return 0

def find_small(n,B,D,rels):
 # Intentionally small: bounded educational search, no completeness claim.
 if n>3 or len(B)>5:return None
 pairs=(0,1,-1,2,-2,3,-3,4,-4,5,-5,6,-6,8,-8,12,-12)
 for d in range(1,7):
  for w in product(pairs,repeat=n):
   if check(n,B,D,rels,1,w,d):return 1,list(w),d
 for w in product((0,1,-1,2,-2,3,-3),repeat=len(B)):
  if check(n,B,D,rels,2,w,1):return 2,list(w),1
 return None
