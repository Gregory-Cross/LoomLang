"""Bounded illustrations of two stated decision-tree premises, not an optimizer."""
from itertools import product
import json

def pairs(xs):
    return any(xs[i] and xs[i+1] for i in range(0,len(xs),2))

def check_return_tree(m):
    """Each pair must have a fixed 0 on a negative leaf for this toy function."""
    false_max=[tuple(v for b in choice for v in ((0,1) if b else (1,0))) for choice in product((0,1),repeat=m)]
    assert len(false_max)==2**m and not any(map(pairs,false_max))
    certs=[]
    for x in false_max:
        k=tuple(i for i,v in enumerate(x) if v==0)
        assert len(k)==m
        certs.append(k)
        # An unresolved zero permits that pair to become true by changing one bit.
        for i in k:
            y=list(x);y[i]=1
            assert pairs(y)
    assert len(set(certs))==2**m
    return len(certs)

def rejected_first_vector(k):
    """k heads and k+1 positions. Fixed final sentinel always fails its check."""
    orders={tuple(k+1 if hit else j for j,hit in enumerate(xs,1))
            for xs in product((False,True),repeat=k)}
    return len(orders)

def main():
    counts={m:check_return_tree(m) for m in range(1,9)}
    rejects={k:rejected_first_vector(k) for k in (1,2,3)}
    assert all(v==2**k for k,v in rejects.items())
    print(json.dumps({"maximal_false_vectors":counts,"literal_reject_vectors":rejects,
       "standing":"bounded examples only; actual proof and parameter regimes in notes"},indent=2,sort_keys=True))
if __name__=="__main__":
    main()
