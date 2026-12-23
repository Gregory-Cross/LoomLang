"""Reviewer's own tools: resolved E3 program -> Python with the price table of EDITION.md E3-b; validator; solver.
Nothing here is taken from the author's scripts. PKG is the package folder; evaluator.py also needs REF, LEAN, SC (a scratch folder)."""
import json, os, sys
sys.setrecursionlimit(20000)
PKG = os.environ["PKG"]
PROGRAM = json.load(open(PKG + "/PROGRAM.json"))
POOL = json.load(open(PKG + "/reader/starts/blind-A-shortest.json"))["pool"]

class Case:
    __slots__ = ("n", "t", "p")
    def __init__(s, n, t, p): s.n, s.t, s.p = n, t, p
    def __eq__(a, b): return type(b) is Case and (a.n, a.t, a.p) == (b.n, b.t, b.p)
    def __hash__(s): return hash((s.n, s.t, s.p))
    def __repr__(s): return f"{s.n}.{s.t}({s.p})"
NONE = Case("option", 0, ()); FALSE = Case("truth", 0, ()); TRUE = Case("truth", 1, ())
ORD = [Case("order", i, ()) for i in range(3)]
A = [0, 0, 0]                                             # work, construction, paid events
def w(x): return x.bit_length() or 1
def h(x): return w(x) if type(x) is int else 1
def pay(a, c): A[0] += a; A[1] += c; A[2] += 1
def add(x, y):
    if type(x) is type(y) is int:
        a, b, r = w(x), w(y), x + y; m = max(a, b)
        pay(a + b + (m+1) + 4*w(2*(a+b+2)) + 2*(m+1), w(r)); return r
    pay(h(x) + h(y) + 1, 0); return NONE
def sub(x, y):
    if type(x) is type(y) is int:
        a, b, r = w(x), w(y), max(x - y, 0); m = max(a, b)
        pay(2*a + b + 4*w(2*(a+b+2)) + 2*(m+1), w(r)); return r
    pay(h(x) + h(y) + 1, 0); return NONE
def compare(x, y):
    if type(x) is type(y) is int:
        a, b = w(x), w(y)
        pay(a + b + 3 + 4*w(2*(a+b+2)) + 1 + (2*a if a == b else 0), 2)
        return ORD[0 if x < y else 1 if x == y else 2]
    pay(h(x) + h(y) + 1, 0); return NONE
def length(x):
    if type(x) is tuple: n = len(x); pay(1 + w(n), w(n)); return n
    pay(h(x) + 1, 0); return NONE
def get(x, i):
    if type(x) is tuple and type(i) is int and i < len(x): pay(2 + w(i), 0); return x[i]
    pay(h(x) + h(i) + 1, 0); return NONE
def tup(*f): pay(sum(map(h, f)) + len(f) + 1, len(f) + 1); return f
def case(n, t, p): pay(h(p) + 2, 2); return Case(n, t, p)

def poolvalue(k, pool=POOL):
    e = pool[k]
    if type(e) is int: return e
    if e[0] == "tuple": return tuple(poolvalue(x, pool) for x in e[1])
    return Case(e[1], e[3], poolvalue(e[4], pool))

def build(program):
    """Program text -> function(value) -> (result, W, C, events)."""
    g = dict(globals()); out = []; lits = {}
    for d, df in program["definitions"].items():
        st = df["sites"]; names = {}; n = [0]
        def nm(b): return names.setdefault(b, "x%d" % len(names))
        params = [nm(f"{d}.{p}") for p in df["parameters"]]
        out.append(f"def f_{d}({','.join(params)}):\n while True:")
        def fresh(): n[0] += 1; return f"t{n[0]}"
        def E(s, ind, tail):
            """Writes statements; returns the variable that holds the value (None if tail: returns)."""
            I = " " * ind; k = st[s]; op = k[0]
            def ret(e):
                if tail: out.append(f"{I}return {e}"); return None
                v = fresh(); out.append(f"{I}{v} = {e}"); return v
            if op == "local": out.append(f"{I}A[0]+=1; A[2]+=1"); return ret(names[k[1]])
            if op == "literal":
                l = f"L{len(lits)}"; lits[l] = poolvalue(k[1]); out.append(f"{I}A[0]+=1; A[2]+=1"); return ret(l)
            if op == "let":
                v = E(k[1], ind, False); out.append(f"{I}{nm(f'{d}.{s}')} = {v}"); return E(k[2], ind, tail)
            if op == "call":
                a = [E(x, ind, False) for x in k[2]]; out.append(f"{I}A[0]+=1; A[2]+=1")
                if tail and k[1] == d:
                    out.append(f"{I}{','.join(params)}, = {','.join(a)},"); out.append(f"{I}continue"); return None
                return ret(f"f_{k[1]}({','.join(a)})")
            if op == "tuple": return ret(f"tup({','.join([E(x, ind, False) for x in k[1]])})")
            if op == "case": return ret(f"case({k[1]!r},{k[2]},{E(k[3], ind, False)})")
            if op == "prim": a = [E(x, ind, False) for x in k[2]]; return ret(f"{k[1]}({a[0]},{a[1]})")
            if op == "length": return ret(f"length({E(k[1], ind, False)})")
            if op == "get": a = E(k[1], ind, False); b = E(k[2], ind, False); return ret(f"get({a},{b})")
            assert op == "case_of", op
            v = E(k[1], ind, False); r = fresh(); assert k[4] is None
            for i, (t, body) in enumerate(k[3]):
                out.append(f"{I}{'el' if i else ''}if type({v}) is Case and {v}.n=={k[2]!r} and {v}.t=={t}:")
                out.append(f"{I} {nm(f'{d}.{s}.b{i}')} = {v}.p")
                b = E(body, ind + 1, tail)
                if not tail: out.append(f"{I} {r} = {b}")
            out.append(f"{I}else: {'return NONE' if tail else r + ' = NONE'}")
            return None if tail else r
        E(df["root"], 2, True)
    g.update(lits); exec("\n".join(out), g); f = g["f_" + program["entry"]]
    def run(x):
        A[0], A[1], A[2] = 1, 0, 1                          # top.entry
        r = f(x); return r, A[0], A[1], A[2]
    return run

# ---- the mathematics, by another way than the author's ----
def isnat(x): return type(x) is int
def val(p): return p[0] - p[1] if type(p) is tuple and len(p) == 2 and all(map(isnat, p)) and 0 in p else None
def pair(z): return (z, 0) if z >= 0 else (0, -z)

def valid(x):
    """The mathematical answer that an input proves, or None. Written from the page and the format in PROOFS.md."""
    if type(x) is not tuple or len(x) != 5: return None
    n, s, t, G, c = x
    if not (isnat(n) and n > 0 and type(G) is tuple and type(c) is tuple and c): return None
    vert = lambda v: isnat(v) and 0 < v <= n
    if not (vert(s) and vert(t)): return None
    E = []
    for e in G:
        if type(e) is not tuple or len(e) != 3 or not vert(e[0]) or not vert(e[1]) or val(e[2]) is None: return None
        E.append((e[0], e[1], val(e[2])))
    def walk(ids, a, b, most):
        if type(ids) is not tuple or len(ids) > most: return None
        if not all(isnat(i) and 0 < i <= len(E) for i in ids): return None
        es = [E[i-1] for i in ids]
        stops = [a] + [e[1] for e in es]; starts = [e[0] for e in es] + [b]
        return sum(e[2] for e in es) if stops == starts else None
    def mask(m):
        if type(m) is not tuple or len(m) != n or not all(isnat(b) and b < 2 for b in m): return None
        return {i + 1 for i, b in enumerate(m) if b}
    if c[0] == 0 and isnat(c[0]) and len(c) == 5:
        S, T, P = mask(c[1]), mask(c[2]), c[3]
        if S is None or T is None or type(P) is not tuple or len(P) != n: return None
        P = [None] + [val(p) for p in P]
        if None in P[1:] or not {s, t} <= S & T or P[s] != 0: return None
        if any(u in S and v not in S or v in T and u not in T for u, v, _ in E): return None
        if any({u, v} <= S & T and P[v] - P[u] > l for u, v, l in E): return None
        return ("shortest", P[t]) if walk(c[4], s, t, n - 1) == P[t] else None
    if c[0] == 1 and isnat(c[0]) and len(c) == 2:
        S = mask(c[1])
        if S is None or s not in S or t in S or any(u in S and v not in S for u, v, _ in E): return None
        return ("no-path", 0)
    if c[0] == 2 and isnat(c[0]) and len(c) == 5 and vert(c[1]) and c[3] != ():
        a, b, q = walk(c[2], s, c[1], n - 1), walk(c[3], c[1], c[1], n), walk(c[4], c[1], t, n - 1)
        return ("unbounded", 0) if None not in (a, b, q) and b < 0 else None
    return None

def decode(r):
    """What the checker's result states; None for a refusal by false or none; anything else is a fault."""
    if r in (NONE, FALSE): return None
    if r.n == "shortest" and val(r.p) is not None: return ("shortest", val(r.p))
    if r.n in ("no-path", "unbounded") and r.p == () and r.t == 0: return (r.n, 0)
    raise ValueError(f"other result {r}")

def simple(n, E, a, b):
    """All simple paths a->b (for a==b: simple cycles) as (length, edge numbers), by plain enumeration."""
    out = []
    def go(v, seen, l, ids):
        for i, (x, y, z) in enumerate(E, 1):
            if x != v: continue
            if y == b: out.append((l + z, ids + (i,)))
            elif y not in seen: go(y, seen | {y}, l + z, ids + (i,))
    go(a, {a}, 0, ())
    return out + ([(0, ())] if a == b else [])

def solve(n, s, t, E):
    """Truth and a certificate, from the enumeration of simple paths and simple cycles (small graphs only)."""
    V = range(1, n + 1)
    fr = {v: simple(n, E, s, v) if v != s else [(0, ())] for v in V}
    to = {v: simple(n, E, v, t) if v != t else [(0, ())] for v in V}
    S = tuple(int(bool(fr[v])) for v in V); T = tuple(int(bool(to[v])) for v in V)
    if not S[t-1]: return ("no-path", 0), (1, S)
    for v in V:
        if S[v-1] and T[v-1]:
            l, ids = min(simple(n, E, v, v))
            if l < 0: return ("unbounded", 0), (2, v, fr[v][0][1], ids, to[v][0][1])
    P = tuple(pair(min(fr[v])[0]) if S[v-1] and T[v-1] else (0, 0) for v in V)
    return ("shortest", val(P[t-1])), (0, S, T, P, min(fr[t])[1])

def graph(n, s, t, E, c): return (n, s, t, tuple((u, v, pair(l)) for u, v, l in E), c)

# ---- start documents ----
def document(x, W=10**9, C=10**9, program=PROGRAM, label="r", names=("K0", "H0")):
    pool = {k: POOL[k] for k in POOL if not k.startswith("v")}; seen = {poolvalue(k): k for k in pool}
    def put(v):
        if v in seen: return seen[v]
        if type(v) is int: e = v
        elif type(v) is tuple: e = ["tuple", [put(y) for y in v]]
        else: e = ["case", v.n, {"option": 2, "truth": 2, "order": 3}.get(v.n, 1), v.t, put(v.p)]
        k = seen[v] = f"v{len(pool)}"; pool[k] = e; return k
    ref = put(x)
    return json.dumps({"batch": "R", "start": label, "context": {"admission": "a", "admission_map": "m", "build": "b",
        "descriptors": {"canonical": names[0], "hash": names[1], "profile": "a3b-pair"}, "export": "b", "program": "p",
        "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool, "admissions": {"H0": ref},
        "offered": ["H0"], "grant": {"W": W, "C": C},
        "declarations": [["shortest", 1], ["no-path", 1], ["unbounded", 1]], "program": program,
        "selection": ["check", "entry", 1], "builtin_pool": ["empty", "none"]}, separators=(",", ":"))
