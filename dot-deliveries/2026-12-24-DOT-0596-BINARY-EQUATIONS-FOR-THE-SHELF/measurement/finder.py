#!/usr/bin/env python3
"""Untrusted GF(2) certificate finder; input human rows low coefficient first, RHS last."""
import json,sys
def pack(doc):
 n=doc['n'];rows=doc['rows']
 if type(n)!=int or n<0 or not isinstance(rows,list):raise ValueError('natural n and list of rows required')
 if any(not isinstance(r,list) or len(r)!=n+1 or any(type(b)!=int or b not in (0,1) for b in r) for r in rows):raise ValueError('each row needs exactly n coefficient bits and one RHS bit')
 return n,[sum(b<<i for i,b in enumerate(r)) for r in rows]
def find(n,rows):
 """Return [n, packed augmented rows, 0, solution] or [...,1, selection]."""
 if type(n)!=int or n<0 or any(type(r)!=int or r<0 or r>=1<<(n+1) for r in rows):raise ValueError('row out of range')
 rows=list(rows);pivot={};mask=(1<<n)-1
 for i,r in enumerate(rows):
  comb=1<<i
  while r&mask:
   j=(r&mask).bit_length()-1
   if j not in pivot:pivot[j]=(r,comb);break
   z,c=pivot[j];r^=z;comb^=c
  else:
   if r>>n:return [n,rows,1,comb]
 x=0
 for j,(r,_) in sorted(pivot.items()):
  if ((r&x).bit_count()&1)!=(r>>n):x|=1<<j
 return [n,rows,0,x]
if __name__=='__main__':
 with open(sys.argv[1],encoding='utf8') as f:n,r=pack(json.load(f))
 print(json.dumps(find(n,r)))
