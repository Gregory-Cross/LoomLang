"""Declared supplemental symbolic correction after frozen B14 table, plus tiny witnesses.
No list of length 10000 is created. Only small n<=10 witness cases execute.
"""
import cost_model as m
import json
from pathlib import Path
P=Path(__file__).resolve().parent
def merge_witness(ranks):
    if len(ranks)<2:return ranks
    a=len(ranks)//2
    # Final two ranks are right then left. Remaining order can be anything
    # respecting each subsequence; use left's a-1 smallest, then right's rest.
    left=ranks[:a-1]+ranks[-1:];right=ranks[a-1:-1]
    assert len(left)==a and len(right)==len(ranks)-a
    return merge_witness(left)+merge_witness(right)
check=0
for n in range(11):
    ranks=list(range(16,16+n)) # uniform width 5
    for p in (False,True):
        for arm in m.ARMS:
            for high in (False,True):
                if arm=="IR":x=list(reversed(ranks)) if high else ranks
                elif arm=="IT":x=ranks if high else list(reversed(ranks))
                else:x=merge_witness(ranks) if high else ranks
                z=list(zip(x,range(n))) if p else x
                _,price=m.calc(z,arm,p)
                assert price==m.formula(n,arm,5,p,high),(n,p,arm,high,price,m.formula(n,arm,5,p,high))
                check+=1
rows=[]
for n in (10,100,10000):
    for p in (False,True):
        for arm in m.ARMS:
            for high in (False,True):
                rows.append(dict(n=n,representation="pairs" if p else "naturals",arm=arm,extreme="max" if high else "min",uniform_bits=15,price=dict(zip(("W","C","E","comparisons","depth"),m.formula(n,arm,15,p,high)))))
(P/"SYMBOLIC-TIGHT-B15.json").write_text(json.dumps(rows,indent=2)+"\n")
print("symbolic B15 corrected attainable table",len(rows),"small constructive witness checks",check)
