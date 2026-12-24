#!/usr/bin/env python3
"""Untrusted augmenting path finder for a finite directed network, indexed edges."""
import json,sys
from collections import deque
def find(n,s,t,edges):
 if any(type(x)!=int for x in (n,s,t)) or not (0<=s<n and 0<=t<n and s!=t):raise ValueError('distinct in-range source/sink required')
 if any(len(e)!=3 or any(type(a)!=int for a in e) or not(0<=e[0]<n and 0<=e[1]<n and e[2]>=0) for e in edges):raise ValueError('edge [u,v,capacity] invalid')
 f=[0]*len(edges);adj=[[] for _ in range(n)]
 for i,(u,v,c) in enumerate(edges):
  adj[u].append((v,i,1));adj[v].append((u,i,-1))
 val=0
 while True:
  parent={s:None};q=deque([s])
  while q and t not in parent:
   a=q.popleft()
   for b,i,dir in adj[a]:
    residual=edges[i][2]-f[i] if dir==1 else f[i]
    if residual>0 and b not in parent:
     parent[b]=(a,i,dir,residual);q.append(b)
  if t not in parent:
   return [n,s,t,[list(e)+[x] for e,x in zip(edges,f)],sum(1<<u for u in parent),val]
  v=t;path=[]
  while v!=s:
   a,i,d,r=parent[v];path.append((i,d,r));v=a
  amt=min(r for _,_,r in path)
  for i,d,_ in path:f[i]+=d*amt
  val+=amt
if __name__=='__main__':
 d=json.load(open(sys.argv[1]));print(json.dumps(find(d['n'],d['source'],d['sink'],d['edges'])))
