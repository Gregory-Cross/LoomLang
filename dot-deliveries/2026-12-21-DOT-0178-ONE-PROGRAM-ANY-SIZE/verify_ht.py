"""Independent finite matcher, adjacency traversal, and row span checks.

This executable never imports the document generator or meter.
"""
from itertools import combinations, permutations
import json
from pathlib import Path
from argparse import ArgumentParser

T_LIMIT=8
SPAN_LIMIT=256

def choose_matching_edges(t):
    assert t in (4,6,T_LIMIT)
    es=list(combinations(range(t),2))
    out=[]
    for choice in combinations(es,t//2):
        if len({x for e in choice for x in e})!=t: continue
        mate=[-1]*t
        for u,v in choice: mate[u],mate[v]=v,u
        out.append(tuple(mate))
    assert len(out)==len(set(out))=={4:3,6:15,8:105}[t]
    return out

def connected_2_regular(a,b):
    # Both adjacency entries are kept even if the two edge colors overlap.
    assert len(a)==len(b)
    q=[0]
    used={0}
    for v in q:
        for w in (a[v],b[v]):
            if w not in used:
                used.add(w)
                q.append(w)
    return int(len(used)==len(a))

def tour_split_pairs(t):
    # Root at 0; keep one of each two directions. Each undirected tour
    # supplies both ordered alternating edge-color splits.
    pairs=set()
    ntours=0
    for perm in permutations(range(1,t)):
        if perm[0]>perm[-1]: continue
        ntours+=1
        tour=(0,*perm,0)
        a,b=[-1]*t,[-1]*t
        for i,(u,v) in enumerate(zip(tour,tour[1:])):
            one=a if i%2==0 else b
            one[u],one[v]=v,u
        pairs.add((tuple(a),tuple(b)))
        pairs.add((tuple(b),tuple(a)))
    assert len(pairs)==2*ntours
    return pairs,ntours

def rank_by_explicit_span(rows):
    span={0}
    for row in rows:
        v=sum(bit<<j for j,bit in enumerate(row))
        if v in span: continue
        span |= {v^w for w in span}
        assert len(span)<=SPAN_LIMIT
    assert (len(span)&(len(span)-1))==0
    return len(span).bit_length()-1,len(span)

def normalized_checks(r,truth):
    t=r["t"]
    matches,good=truth[t]
    ps=[tuple(v) for v in r["matrix_order_mates"]]
    h=r["compatibility_table"]
    assert sorted(ps)==sorted(matches)
    assert len(h)==len(ps) and all(len(y)==len(ps) for y in h)
    for i,a in enumerate(ps):
        for j,b in enumerate(ps):
            assert type(h[i][j]) is int and h[i][j]==int((a,b) in good),(t,i,j)
    rank,size=rank_by_explicit_span(h)
    assert rank=={4:2,6:4,8:8}[t]==r["answer"]
    return {"t":t,"arm":r["arm"],"entries_verified":len(ps)**2,"rank":rank,"span_members":size}

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("panel",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    pan=json.loads(a.panel.read_text())
    truth={}
    rows=[]
    for t in sorted({x["t"] for x in pan["runs"] if x["status"]=="returned"}):
        m=choose_matching_edges(t)
        c={(a,b) for a in m for b in m if connected_2_regular(a,b)}
        d,ntours=tour_split_pairs(t)
        assert c==d
        matrix=[[int((a,b) in d) for b in m] for a in m]
        rank,span=rank_by_explicit_span(matrix)
        assert rank=={4:2,6:4,8:8}[t]
        assert set(map(sum,matrix))=={{4:2,6:8,8:48}[t]}
        truth[t]=(m,c)
        rows.append(dict(t=t,pairings=len(m),unoriented_tours=ntours,ones=len(c),rank=rank,
                         span=span,entries_checked=len(m)**2,row_weight=sum(matrix[0])))
    effects=[normalized_checks(r,truth) for r in pan["runs"] if r["status"]=="returned"]
    out={"truth":rows,"completed_run_checks":effects,
         "document_matrix_entries_checked":sum(x["entries_verified"] for x in effects)}
    a.out.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,sort_keys=True))
if __name__=="__main__": main()
