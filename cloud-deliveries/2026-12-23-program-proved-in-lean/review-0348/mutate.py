"""Random graphs with n<=5, m<=8, mixed and very long weights: own true certificate accepted with the true answer; mutants and
malformed inputs judged by the own validator and by the truth. mutate.py SEED GRAPHS"""
import collections, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
ODD = [NONE, FALSE, TRUE, ORD[1], Case("shortest", 0, (0, 0)), (), (0,), (0, 0), (1, 1), (0, 0, 0), 0, 1, 2, 3, 2**70]
def places(x, p=()):
    yield p
    if type(x) is tuple:
        for i, y in enumerate(x): yield from places(y, p + (i,))
def at(x, p):
    for i in p: x = x[i]
    return x
def put(x, p, v): return v if not p else x[:p[0]] + (put(x[p[0]], p[1:], v),) + x[p[0]+1:]
def mutant(x, r, below=()):
    ps = [p for p in places(x) if p[:len(below)] == below]; p = r.choice(ps); v = at(x, p); k = r.random()
    if type(v) is int: return put(x, p, r.choice([v + 1, max(v - 1, 0), r.randrange(8), 0, 1, r.choice(ODD)]))
    if type(v) is not tuple or k < .15: return put(x, p, r.choice(ODD))
    i = r.randrange(len(v) + 1)
    if k < .4: return put(x, p, v[:i] + v[i+1:])
    if k < .6: return put(x, p, v[:i] + (r.choice([r.choice(ODD), v[i-1] if v else 0, r.randrange(6)]),) + v[i:])
    if k < .8 and len(v) > 1: a = list(v); j = r.randrange(len(a)); i %= len(a); a[i], a[j] = a[j], a[i]; return put(x, p, tuple(a))
    if len(v) == 2: return put(x, p, (v[1], v[0]))
    return put(x, p, v + v[:1])
def graphs(r, k):
    for _ in range(k):
        n = r.randint(1, 5); m = r.randint(0, 8); big = r.choice([2, 2, 5, 5, 40, 2**90]); lo = r.choice([-big, -big // 4, -1, 0])
        E = [(r.randint(1, n), r.randint(1, n), r.randint(lo, big)) for _ in range(m)]
        s, t = r.randint(1, n), r.choice([r.randint(1, n)] * 3 + [n]); yield n, s, t, E, *solve(n, s, t, E)
def battery(seed, k, each):
    r = random.Random(seed)
    for n, s, t, E, truth, c in graphs(r, k):
        x = graph(n, s, t, E, c); yield "true", x, truth
        for i in range(each):
            y = mutant(x, r, (4,) if i % 2 else ())
            if i % 5 == 4: y = mutant(y, r)
            yield "mutant", y, truth if type(y) is tuple and y[:4] == x[:4] else None
        # a false answer with everything else kept
        if truth[0] == "shortest" and s != t:
            P = list(c[3]); P[t-1] = pair(truth[1] + r.choice([-1, 1])); yield "false distance", x[:4] + (c[:3] + (tuple(P), c[4]),), truth
        if truth[0] != "no-path": yield "false no-path", x[:4] + ((1, tuple(r.randint(0, 1) for _ in range(n))),), truth
        # cheapest cycle anywhere with real connectors where they exist
        v = r.randint(1, n); q = min(simple(n, E, v, v))[1]
        one = lambda a, b: (sorted(simple(n, E, a, b))[0][1] if simple(n, E, a, b) and a != b else ())
        yield "cycle somewhere", x[:4] + ((2, v, one(s, v), q, one(v, t)),), truth
if __name__ == "__main__":
    run = build(PROGRAM); count = collections.Counter(); bad = []
    for kind, x, truth in battery(int(sys.argv[1]), int(sys.argv[2]), 40):
        got = decode(run(x)[0]); v = valid(x); count[kind + (" accepted" if got else " refused")] += 1
        if kind == "true": count["truth " + truth[0]] += 1; bad += [("right one refused", x, got, truth)] * (got != truth)
        if got != v: bad.append(("differs from validator", x, got, v))
        if got and truth and got != truth: bad.append(("WRONG ACCEPTED", x, got, truth))
        if got and not truth:                                   # the graph or query was changed too: solve it anew
            G = [(a, b, val(l)) for a, b, l in x[3]]; count["mutated graphs solved anew"] += 1
            used = sorted({v for e in G for v in e[:2]} | {x[1], x[2]}); new = {v: i for i, v in enumerate(used, 1)}  # n may be 2^70
            if solve(len(used), new[x[1]], new[x[2]], [(new[a], new[b], l) for a, b, l in G])[0] != got: bad.append(("WRONG ACCEPTED", x, got))
    print("seed", sys.argv[1], dict(count), "faults", len(bad), bad[:3])
