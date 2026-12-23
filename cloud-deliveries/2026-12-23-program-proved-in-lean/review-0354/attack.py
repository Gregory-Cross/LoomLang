"""attack.py PACKAGE [snf|ob] : exhaustive small certificates, random true ones, mutations, malformed inputs, planted faults.
Every answer of the checker is compared with mathside.py. Prints one JSON line per part: counts by kind; disagreements must be 0."""
import copy, itertools, json, random, sys, collections, time
from e3price import *
from mathside import *
P, kind = sys.argv[1:3]; rng = random.Random(354)
doc = json.load(open(f"{P}/PROGRAM-{kind}.json"))
conv, truth = (snf_input, snf_true) if kind == "snf" else (ob_input, ob_true)
def cid(U, V, A, D, q): m, n = len(U), len(V); return dict(m=m, n=n, A=A, D=D, U=U, Ui=U, V=V, Vi=V, B=A, q=q)

def ex_1x1():
    R = range(-2, 3)
    for a, d, u, ui, v, vi, b in itertools.product(R, repeat=7): yield dict(m=1, n=1, A=[[a]], D=[[d]], U=[[u]], Ui=[[ui]], V=[[v]], Vi=[[vi]], B=[[b]], q=[])
def ex_diag():
    for a, b, c, d in itertools.product(range(-2, 5), repeat=4):
        for q in range(-2, 5): yield cid(eye(2), eye(2), [[a, b], [c, d]], [[a, b], [c, d]], [q])
def ex_chain3():
    for a, b, c in itertools.product(range(-1, 7), repeat=3):
        for q in itertools.product(range(-1, 4), repeat=2): D = [[a, 0, 0], [0, b, 0], [0, 0, c]]; yield cid(eye(3), eye(3), D, D, list(q))
def ex_rect():
    """1x2 and 2x1 with all pairs of 2x2 matrices with entries -1..1 as transform and inverse; D computed from the transform."""
    M = [[[a, b], [c, d]] for a, b, c, d in itertools.product((-1, 0, 1), repeat=4)]
    for T in M:
        for Ti in M:
            for a, b in ((0, 0), (1, 0), (2, 0), (0, 1), (2, 2)):
                A = [[a, b]]; yield dict(m=1, n=2, A=A, D=mul(A, T, 1, 2, 2), U=[[1]], Ui=[[1]], V=T, Vi=Ti, B=A, q=[])
                A = [[a], [b]]; B = mul(T, A, 2, 2, 1); yield dict(m=2, n=1, A=A, D=B, U=T, Ui=Ti, V=[[1]], Vi=[[1]], B=B, q=[])
def rand_matrix():
    m, n = rng.randint(0, 4), rng.randint(0, 4); s = rng.choice((1, 3, 9, 1000)) if m * n < 10 else 3
    A = [[rng.randint(-s, s) for _ in range(n)] for _ in range(m)]
    if m > 1 and rng.random() < .4: A[-1] = [2 * x for x in A[0]]                     # lower rank
    if m and rng.random() < .15: A[rng.randrange(m)] = [0] * n
    return A, m, n
def true_snf():
    for A in itertools.product(range(-2, 3), repeat=4): yield smith([list(A[:2]), list(A[2:])], 2, 2)
    for m in range(5):
        for n in range(5): yield smith([[0] * n for _ in range(m)], m, n)
    for _ in range(900): yield smith(*rand_matrix())

def ex_ob():
    R = range(-2, 3)
    for a, b, y, q, t in itertools.product(R, repeat=5):
        for g in range(-2, 5):
            for r in range(-1, 5): yield dict(m=1, n=1, A=[[a]], b=[b], y=[y], g=g, q=[q], t=t, r=r)
def ex_ob_empty():
    for g, t, r in itertools.product(range(-3, 5), repeat=3):
        for n in range(3): yield dict(m=0, n=n, A=[], b=[], y=[], g=g, q=[0] * n, t=t, r=r)
        for b, y in itertools.product(range(-2, 4), repeat=2): yield dict(m=1, n=0, A=[[]], b=[b], y=[y], g=g, q=[], t=t, r=r)
def systems():
    for a in itertools.product(range(-2, 3), repeat=4):
        for b in itertools.product(range(-1, 3), repeat=2): yield [list(a[:2]), list(a[2:])], list(b), 2, 2
    for _ in range(1500):
        A, m, n = rand_matrix(); yield A, [rng.randint(-5, 5) for _ in range(m)], m, n

def mutate(c):
    """One or two changes that keep every field a list of integers, so that mathside can judge them."""
    c = copy.deepcopy(c)
    for _ in range(rng.choice((1, 1, 2))):
        k = rng.choice([k for k in c]); v = c[k]
        if type(v) is int: c[k] = v + rng.choice((-1, 1)) if k in "mn" and v else rng.choice((v + 1, v - 1, -v, 0, 2 * v)) if k not in "mn" else v + 1; continue
        how = rng.randrange(6)
        if how == 0 and v: v.pop(rng.randrange(len(v)))
        elif how == 1 and v: v.append(copy.deepcopy(rng.choice(v)))
        elif v and type(v[0]) is list:
            row = rng.choice(v)
            if how == 2 and row: row.pop()
            elif how == 3: row.append(0)
            elif how == 4 and len(v) > 1: i, j = rng.sample(range(len(v)), 2); v[i], v[j] = v[j], v[i]
            elif row: i = rng.randrange(len(row)); row[i] = rng.choice((row[i] + 1, row[i] - 1, -row[i], 0, 2 * row[i]))
        elif v: i = rng.randrange(len(v)); v[i] = rng.choice((v[i] + 1, v[i] - 1, -v[i], 0, 2 * v[i]))
        else: v.append([] if k not in "qby" else 0)
    return c

JUNK = [0, 1, 7, (), (0,), NONE, Case(("option", 1, 0)), Case(("order", 1, ())), Case(("zrow", 0, ())), Case(("zrow", 1, ())), Case(("zrow", 0, z(1))), Case(("zrow", 1, z(-1))), Case(("zrow", 0, (1,))), (z(1),), ((z(1),),), z(0), z(-1), z(1)]
def paths(x, at=()):
    yield at
    if type(x) is tuple:
        for i, y in enumerate(x): yield from paths(y, at + (i,))
    elif type(x) is Case: yield from paths(x[2], at + ("p",))
def put(x, at, v):
    if not at: return v
    if at[0] == "p": return Case((x[0], x[1], put(x[2], at[1:], v)))
    return x[:at[0]] + (put(x[at[0]], at[1:], v),) + x[at[0] + 1:]
def readable(x):
    """Decode a value to a certificate, or None if it does not have the page's form at all."""
    def num(y): return None if type(y) is not Case or y[0] != "zrow" or type(y[2]) is not int else y[2] if y[1] == 0 else -y[2] - 1
    def vec(y):
        if type(y) is not tuple: return None
        r = [num(u) for u in y]; return None if None in r else r
    def matr(y):
        if type(y) is not tuple: return None
        r = [vec(u) for u in y]; return None if None in r else r
    names = [("m", 0), ("n", 0), *((k, matr) for k in ("A", "D", "U", "Ui", "V", "Vi", "B")), ("q", vec)] if kind == "snf" else \
            [("m", 0), ("n", 0), ("A", matr), ("b", vec), ("y", vec), ("g", num), ("q", vec), ("t", num), ("r", num)]
    if type(x) is not tuple or len(x) != len(names): return None
    c = {k: (y if type(y) is int else None) if f == 0 else f(y) for (k, f), y in zip(names, x)}
    return None if any(v is None for v in c.values()) else c

def main(run, small=False):
    bad = collections.Counter(); first = {}
    def part(name, inputs, judge):
        t = time.time(); n = collections.Counter()
        for x, want in inputs:
            got = run(x)[0]; ok = judge(got, want); n["accepted" if got == 1 and type(got) is int else "refused with 0" if got == 0 and type(got) is int else f"other: {got}"] += 1
            if not ok: bad[name] += 1; first.setdefault(name, (want, repr(got), repr(x)[:300]))
        if not small: print(json.dumps({"part": name, **n, "disagreements": bad[name], "seconds": round(time.time() - t)}), flush=True)
    same = lambda got, want: type(got) is int and got == int(want)
    thin = lambda g, s: itertools.islice(g, 0, None, s if small else 1)
    if kind == "snf":
        T = list(true_snf()); assert all(snf_true(c) for c in T)
        for name, g, s in (("every 1x1, seven entries -2..2", ex_1x1(), 17), ("every 2x2 D with q, identity transforms", ex_diag(), 7), ("every diagonal 3x3 -1..6 with q", ex_chain3(), 7), ("1x2 and 2x1, every pair of transforms -1..1", ex_rect(), 23)):
            part(name, ((conv(c), truth(c)) for c in thin(g, s)), same)
        part("true certificates by own Smith form", ((conv(c), True) for c in thin(T, 9)), same)
    else:
        S = [(s, soluble(*s), obstruction(*s)) for s in thin(systems(), 11)]
        assert all(sol == (c is None) for _, sol, c in S)                     # the obstruction exists iff insoluble: two methods
        if not small: print(json.dumps({"systems decided by minors": len(S), "soluble": sum(s for _, s, _ in S), "insoluble": sum(not s for _, s, _ in S)}))
        T = [c for *_, c in S if c]; assert all(ob_true(c) for c in T)
        for name, g, s in (("every 1x1, -2..2, g -2..4, r -1..4", ex_ob(), 17), ("m = 0 or n = 0", ex_ob_empty(), 3)): part(name, ((conv(c), truth(c)) for c in thin(g, s)), same)
        part("a certificate for every insoluble system", ((conv(c), True) for c in T), same)
    M = [mutate(rng.choice(T)) for _ in range(1500 if small else 25000)]
    part("random mutations", ((conv(c), truth(c)) for c in M if c["m"] >= 0 and c["n"] >= 0), same)
    def junk(k):
        for _ in range(k):
            x = conv(rng.choice(T)); at = rng.choice(list(paths(x))[1:]); y = put(x, at, rng.choice(JUNK)); c = readable(y); yield y, c is not None and truth(c)
    part("one part replaced by a value of another kind", junk(600 if small else 12000), same)
    def outer():
        for v in JUNK: yield v, False
        for c in T[:40]: x = conv(c); yield from ((x[:-1], False), (x + (0,), False), (x[1:], False), (x + x, False))
    part("the whole input has a wrong form", outer(), lambda got, want: got != 1)
    return bad, first
if __name__ == "__main__":
    bad, first = main(load(doc["program"], doc["pool"])); print(json.dumps({"first disagreement of each part": first}))
    # Planted faults: a copy of the program in which one check answers 1.
    def plant(name, change):
        d = copy.deepcopy(doc); change(d["program"]["definitions"]); b, f = main(load(d["program"], d["pool"]), True)
        print(json.dumps({"planted": name, "noticed": sum(b.values()), "in": list(b)}), flush=True)
    def constant(f):
        def g(defs): defs[f] = {"parameters": defs[f]["parameters"], "sites": {"s0": ["literal", "one"]}, "root": "s0"}
        return g
    for f in (("product", "inverse", "diagonal", "divisions", "vecok", "matok", "z_isint") if kind == "snf" else ("congruences", "vecok", "matok", "z_isint")): plant(f + " always 1", constant(f))
    if kind == "snf":
        def zero_sign(defs):                                                 # a negative diagonal entry is let through
            for s, node in defs["diagonal"]["sites"].items():
                if node[0] == "case_of" and node[2] == "zrow": node[3][1][1] = None
            for s, node in list(defs["diagonal"]["sites"].items()):
                if node[0] == "case_of" and node[2] == "zrow": k = s + "x"; defs["diagonal"]["sites"][k] = ["literal", "one"]; node[3][1][1] = k
        plant("sign of the diagonal not tested", zero_sign)
        def one_inverse(defs):
            calls = [n for n in defs["main"]["sites"].values() if n[0] == "call" and n[1] == "inverse"]; calls[1][2] = copy.copy(calls[0][2])
        plant("V Vi = I not tested (U Ui twice)", one_inverse)
    else:
        def swap(which):
            def g(defs):
                s = [n for n in defs["main"]["sites"].values() if n[0] == "case_of" and defs["main"]["sites"][n[1]][:2] == ["call", "cmp"]][which]
                one = [b for j, b in s[3] if defs["main"]["sites"][b] == ["literal", "one"]][0]; s[3] = [[j, one] for j in (0, 1, 2)]
            return g
        for i, nm in enumerate(("0 < g", "0 < r", "r < g")): plant(nm + " not tested", swap(i))
