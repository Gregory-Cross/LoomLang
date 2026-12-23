"""Main reader's second count of the joint table (perimeter, cut cells), n = 1..N, by growth from size to size and sets.
Another method than 0297/boxes.c. usage: python3 -I grow_joint.py N [plant]"""
import sys
from collections import Counter
N, plant = int(sys.argv[1]), len(sys.argv) > 2
nb = lambda c: ((c[0]+1,c[1]),(c[0]-1,c[1]),(c[0],c[1]+1),(c[0],c[1]-1))
def norm(s):
    a = min(x for x, _ in s); b = min(y for _, y in s)
    return frozenset((x-a, y-b) for x, y in s)
def stat(s):
    p = sum(q not in s for c in s for q in nb(c)); cut = 0
    for v in s:
        r = set(s); r.discard(v)
        if not r: continue
        st = [r.pop()]
        while st:
            for q in nb(st.pop()):
                if q in r and not (plant and q[0] == 0): r.discard(q); st.append(q)
        cut += bool(r)
    return p, cut
gen = {frozenset([(0,0)])}
for n in range(1, N+1):
    t = Counter(map(stat, gen))
    print(n, len(gen), " ".join(f"({p},{c}):{k}" for (p, c), k in sorted(t.items())), flush=True)
    if n < N: gen = {norm(s | {q}) for s in gen for c in s for q in nb(c) if q not in s}
