"""Validate exact published C7 Example 6.1 only."""
from itertools import combinations
from pathlib import Path
import json
G=set(range(7))
subs=[frozenset(C) for k in range(8) for C in combinations(G,k)]
def ordinary(S):
    return not any((a+b)%7 in S for a in S for b in S)
def distinct(S):
    return not any((a+b)%7 in S-{a,b} for a,b in combinations(S,2))
def maximal(p):
    A=[S for S in subs if p(S)]
    return [S for S in A if not any(S<T for T in A)]
F=maximal(ordinary); D=maximal(distinct)
assert (len(F),len(D))==(9,14)
assert {2,3} in F and {3,4} in F and {2,3,4} in D
r={'group':'C7','counts':[len(F),len(D)],'ordinary':[sorted(S) for S in F],'distinct':[sorted(S) for S in D],'source_example_memberships':True}
Path(__file__).with_name('C7-SOURCE-RESULT.json').write_text(json.dumps(r,indent=2)+'\n')
print('Example 6.1 C7 9/14 PASS; three memberships PASS')
