"""Independent checker for the three supplied finite graph tables only."""
import argparse
from itertools import combinations, permutations
from pathlib import Path
import json

WIDTHS=(4,6,8)
MCOUNT={4:3,6:15,8:105}
WANT={4:2,6:4,8:8}

def matching_keys(n):
    # Permute vertices, join adjacent items, then canonicalize the labeled
    # edge set. This is not the program's first-free pairing procedure.
    if n not in WIDTHS:
        raise ValueError("finite fixture: only 4,6,8")
    keys=set()
    for p in permutations(range(n)):
        q=tuple(sorted(tuple(sorted((p[i],p[i+1]))) for i in range(0,n,2)))
        keys.add(q)
    assert len(keys)==MCOUNT[n]
    return keys

def edge_key(mates):
    assert set(mates)==set(range(len(mates)))
    assert all(i!=x and mates[x]==i for i,x in enumerate(mates))
    return tuple((i,x) for i,x in enumerate(mates) if i<x)

def mark(n,a,b):
    # Unify components by recoloring; keep double edge endpoints as separate
    # prescribed incidences. No traversal order or paired-hop clock.
    colors=list(range(n))
    degrees=[0]*n
    for i,j in (*a,*b):
        degrees[i]+=1;degrees[j]+=1
        v=colors[j];u=colors[i]
        colors=[u if x==v else x for x in colors]
    assert min(degrees)==max(degrees)==2
    return int(len(set(colors))==1)

def span_count(matrix):
    s={0}
    for row in matrix:
        value=0
        for v in row: value=2*value+v
        fresh={x^value for x in s}
        s.update(fresh)
        if len(s)>256:raise AssertionError("fixture span cap")
    return len(s)

def check(path):
    x=json.loads(path.read_bytes())
    assert set(y["t"] for y in x)==set(WIDTHS)
    results=[]
    for r in x:
        n=r["t"];q=[edge_key(v) for v in r["pairings"]]; mat=r["matrix"]
        assert len(set(q))==len(q)==MCOUNT[n] and set(q)==matching_keys(n)
        assert len(mat)==len(q) and all(len(row)==len(q) for row in mat)
        control=0
        for i,a in enumerate(q):
            for j,b in enumerate(q):
                assert type(mat[i][j]) is int and mat[i][j]==mark(n,a,b),(n,i,j)
                control+=1
        assert all(mat[i][i]==0 for i in range(len(q)))
        assert all(mat[i][j]==mat[j][i] for i,j in combinations(range(len(q)),2))
        span=span_count(mat)
        assert span==2**WANT[n] and r["answer"]==WANT[n]
        results.append(dict(t=n,matching_keys=len(q),entries_independently_checked=control,
                            ones=sum(map(sum,mat)),span_members=span,rank=WANT[n]))
    return results
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("path",type=Path);a.add_argument("--out",type=Path,required=True)
    p=a.parse_args();b=check(p.path)
    p.out.write_text(json.dumps(b,indent=2)+"\n")
    print(b)
if __name__=="__main__": main()
