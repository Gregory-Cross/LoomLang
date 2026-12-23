"""Every small graph, query and certificate: checker = own validator, and every accepted answer = truth by enumeration.
exhaustive.py 1|2  (n)."""
import collections, itertools, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
n = int(sys.argv[1]); run = build(PROGRAM); count = collections.Counter(); bad = []
V = range(1, n + 1); arcs = [(u, v, l) for u in V for v in V for l in (-1, 0, 1)]
def lists(m, top): return [p for k in range(top + 1) for p in itertools.product(range(1, m + 1), repeat=k)] + [(0,), (m + 1,)]
masks = list(itertools.product((0, 1), repeat=n)); pots = list(itertools.product(map(pair, (-1, 0, 1)), repeat=n))
for m in range(0, 4 if n == 1 else 3):
    for E in itertools.combinations_with_replacement(arcs, m):
        for s in V:
            for t in V:
                truth, own = solve(n, s, t, E); hits = collections.Counter()
                if decode(run(graph(n, s, t, E, own))[0]) != truth: bad.append(("right one refused", n, s, t, E, own))
                count["true certificates accepted"] += 1; count["truth " + truth[0]] += 1
                certs = itertools.chain(((1, S) for S in masks),
                    ((0, S, T, P, p) for S in masks for T in masks for P in pots for p in lists(m, n)),
                    ((2, c, p, q, r) for c in range(n + 2) for p in lists(m, n - 1) for q in lists(m, n + (n == 1)) for r in lists(m, n - 1)))
                for c in certs:
                    x = graph(n, s, t, E, c); got = decode(run(x)[0]); count["certificates"] += 1
                    if got != valid(x): bad.append(("differs from validator", x, got))
                    if got:
                        hits[got] += 1; count["accepted " + got[0]] += 1
                        if got != truth: bad.append(("WRONG ACCEPTED", x, got, truth))
                if not hits: bad.append(("nothing accepted", n, s, t, E, truth))
print("n", n, dict(count), "faults", len(bad), bad[:3])
