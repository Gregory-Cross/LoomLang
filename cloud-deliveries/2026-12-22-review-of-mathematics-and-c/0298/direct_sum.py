"""Direct sums s+t with D(s)=0 and D(t)=|s| des(t): simple sums that pass, both parts moving. usage: python3 -B direct_sum.py [SIZE=7]"""
import sys
from support import words, desc, D, inv, typ
top = int(sys.argv[1]) if len(sys.argv) > 1 else 7
for a in (2, 3, 4):
    s = tuple(range(1, a)) + (0,)
    for m in range(3, top+1):
        hits = [t for t in words((m,)) if D(t) == a*len(desc(t))]
        if hits:
            one = min(hits, key=lambda t: (len(desc(t)), t)); w = s + tuple(v + a for v in one)
            print("cycle", a, "then cycle", m, "count", len(hits), "first", one, "sum", w, "type", typ(w), "inv", inv(w), "maj", sum(desc(w)))
        else: print("cycle", a, "then cycle", m, "none")
