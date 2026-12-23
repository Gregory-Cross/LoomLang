"""The checker against the two definitions. usage: search5.py PROGRAM START [REF SHARED_DIR] ; faults planted in the judge by FAULT=d0|ub|col"""
import sys, os, json, random, itertools, collections, time
from graph5 import *; from solve5 import certificate, right
P = json.load(open(sys.argv[1])); T = json.load(open(sys.argv[2])); F = os.environ.get("FAULT")
POOL = {k: v for k, v in T["pool"].items() if not k.startswith("v")}
def judge(A, b, n, c):
    if F == "d0" and c.get("denominator") == 0: c = {**c, "denominator": 0}; return "solution" if all(sum(x*y for x, y in zip(r, c["numerators"])) == 0 for r in A) else None
    if F == "ub" and "multipliers" in c: return "contradiction" if all(sum(u*r[j] for u, r in zip(c["multipliers"], A)) == 0 for j in range(n)) else None
    if F == "col" and "multipliers" in c and n: return right([r[:-1] for r in A], b, n - 1, c)
    return right(A, b, n, c)
def mine(A, b, n, c):
    r = show(run(P, POOL, want_input({"A": A, "b": b, "n": n, "certificate": c})))
    return {"solution.0(⟨⟩)": "solution", "contradiction.0(⟨⟩)": "contradiction", "truth.0(⟨⟩)": None, "option.0(⟨⟩)": None}[r]
C = collections.Counter(); bad = []; t0 = time.time(); keep = []
def one(A, b, n, c, fam):
    w, g = judge(A, b, n, c), mine(A, b, n, c); C[fam, g or "not accepted"] += 1
    if w != g: bad.append((A, b, c, w, g))
    # truth of an accepted answer, by solving the system anew
    if g and ("multipliers" in certificate(A, b, n)) != (g == "contradiction"): bad.append(("FALSE ANSWER", A, b, c))
    return g
small = (-1, 0, 1)
for m, n in ((0,0),(0,1),(0,2),(1,0),(2,0),(1,1),(1,2),(2,1)):
    for a in itertools.product(small, repeat=m*n):
        A = [list(a[i*n:i*n+n]) for i in range(m)]
        for b in itertools.product(small, repeat=m):
            for z in itertools.product(small, repeat=n):
                for d in (0, 1, 2): one(A, list(b), n, {"numerators": list(z), "denominator": d}, "small")
            for u in itertools.product(small, repeat=m): one(A, list(b), n, {"multipliers": list(u)}, "small")
R = random.Random(5)
for k in range(700):
    m, n = R.randint(1, 4), R.randint(1, 4); s = R.choice((2, 6, 15))
    A = [[R.randint(-s, s) for _ in range(n)] for _ in range(m)]
    if m > 1 and R.random() < .6:
        p, q = R.randint(-2, 2), R.randint(-2, 2); A[-1] = [p*x + q*y for x, y in zip(A[0], A[m-2])]
    b = [R.randint(-s, s) for _ in range(m)]
    if R.random() < .4: x = [R.randint(-3, 3) for _ in range(n)]; b = [sum(p*q for p, q in zip(r, x)) for r in A]
    c = certificate(A, b, n)
    if k % 2:                      # one entry of the certificate or system off by one
        w = R.choice("cAb")
        if w == "A": A[R.randrange(m)][R.randrange(n)] += R.choice((-1, 1))
        elif w == "b": b[R.randrange(m)] += 1
        else:
            v = c.get("multipliers") or c["numerators"]; v[R.randrange(len(v))] += R.choice((-1, 1))
    try: g = one(A, b, n, c, "random")
    except Capped: C["random", "CAPPED"] += 1; continue
    keep.append((A, b, n, c, g))
print("answers by kind:"); [print("  ", k, v) for k, v in sorted(C.items())]
print("disagreements:", len(bad), "first:", bad[:1], "| fault planted in the judge:", F)
if len(sys.argv) > 3:
    sys.path.insert(0, sys.argv[4]); import ref; diff = 0; K = collections.Counter()
    for A, b, n, c, g in keep[:int(os.environ.get("N", 120))]:
        pool = dict(POOL); names = {}
        def put(v):                                    # my own start builder
            for k in POOL:
                if value(POOL, k) == v: return k
            if v in names: return names[v]
            spec = v if isn(v) else ["tuple", [put(x) for x in v[1:]]] if ist(v) else ["case", v[1], 2, v[2], put(v[3])]
            names[v] = "w%d" % len(names); pool[names[v]] = spec; return names[v]
        top = put(want_input({"A": A, "b": b, "n": n, "certificate": c}))
        doc = {**T, "pool": pool, "admissions": {"H0": top}, "program": P}
        rc, out, err = ref.run(sys.argv[3], doc, "ordinary"); r = json.loads(out.splitlines()[-1])["projection"].get("result") if rc == 0 else "exit %d %s" % (rc, err[:80])
        K[r] += 1; diff += r != show(run(P, POOL, want_input({"A": A, "b": b, "n": n, "certificate": c})))
    print("reference evaluator:", dict(K), "different from mine:", diff)
print("seconds", round(time.time() - t0, 1), file=sys.stderr)
