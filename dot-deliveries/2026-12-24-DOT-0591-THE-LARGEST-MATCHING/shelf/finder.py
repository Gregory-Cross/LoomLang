#!/usr/bin/env python3
"""Small untrusted producer of bipartite matching + cover. The Loom checker is separate."""
import json,sys
from collections import deque
def nat(v):return type(v) is int and v>=0
def find(d):
    L,R,edges=d['left'],d['right'],d['edges']
    if not(nat(L) and nat(R) and L+R<=10000 and type(edges) is list and len(edges)<=100000):
        raise ValueError("finder limits: natural side counts total ≤10000, at most 100000 edges")
    adj=[[] for _ in range(L)]
    for e in edges:
        if not(type(e) is list and len(e)==2 and nat(e[0]) and nat(e[1]) and e[0]<L and e[1]<R):
            raise ValueError("edge not a pair of in-range vertices")
        adj[e[0]].append(e[1])
    # Distinct graph edges, preserving order for deterministic certificates.
    adj=[list(dict.fromkeys(row)) for row in adj]
    match_l={};match_r={}
    def reach():
        roots=[u for u in range(L) if u not in match_l]
        seen_l=set(roots);prev_r={};todo=deque(roots)
        while todo:
            u=todo.popleft()
            for v in adj[u]:
                if match_l.get(u)==v or v in prev_r:continue
                prev_r[v]=u
                if v not in match_r:return seen_l,prev_r,v
                w=match_r[v]
                if w not in seen_l:seen_l.add(w);todo.append(w)
        return seen_l,prev_r,None
    while True:
        U,V,end=reach()
        if end is None:break
        v=end
        while True:
            u=V[v];old=match_l.get(u)
            match_l[u]=v;match_r[v]=u
            if old is None:break
            v=old
    return {'left':L,'right':R,'edges':edges,
        'matching':[[u,v] for u,v in sorted(match_l.items())],
        'left_cover':[u for u in range(L) if u not in U],'right_cover':sorted(V)}
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit("usage: finder.py graph.json claim.json")
    with open(sys.argv[1]) as f:d=json.load(f)
    with open(sys.argv[2],'w') as f:json.dump(find(d),f,indent=2);f.write('\n')
