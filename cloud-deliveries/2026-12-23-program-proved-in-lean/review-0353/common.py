"""Own accounting interpreter for PROGRAM.json (prices from EDITION.md E3-b), own oracle, own start documents.
Nothing of the package is imported. Values: int, tuple, Case = ('#', choice, number, payload) as a Tag object."""
import json, os, sys
from math import isqrt
sys.setrecursionlimit(1000000); sys.set_int_max_str_digits(0)
SCRATCH = os.environ["SCRATCH"]
PKG = SCRATCH + "/w0353/dot-deliveries/2026-12-23-DOT-0353-PELLS-EQUATION-WITH-EVIDENCE"
class Tag:
    __slots__ = ("c", "n", "v")
    def __init__(s, c, n, v): s.c, s.n, s.v = c, n, v
    def __eq__(s, o): return isinstance(o, Tag) and (s.c, s.n, s.v) == (o.c, o.n, o.v)
    def __hash__(s): return hash((s.c, s.n, s.v))
    def __repr__(s): return f"{s.c}.{s.n}({show(s.v)})"
def show(v): return "⟨" + ",".join(map(show, v)) + "⟩" if type(v) is tuple else str(v)
NONE = Tag("option", 0, ()); ORD = [Tag("order", i, ()) for i in range(3)]
class Cut(Exception): pass
def bl(n): return n.bit_length() or 1
def h(v): return bl(v) if type(v) is int else 1
def load(): return json.load(open(PKG + "/PROGRAM.json", encoding="utf-8"))
class Machine:
    def __init__(self, doc, cap=None):
        self.doc, self.cap, self.fun = doc, cap, {}
        defs = doc["program"]["definitions"]
        for name, f in defs.items(): self.fun[name] = self.define(name, f)
    def run(self, v):
        self.W, self.C, self.E, self.top = 1, 0, 1, 0
        return self.fun["main"]([v])
    def pay(self, w, c):
        if self.cap is not None and self.W + w > self.cap: raise Cut
        self.W += w; self.C += c; self.E += 1
    def define(self, name, f):
        if "root" in f:
            body, ps = self.site(name, f["sites"], f["root"]), [name + "." + p for p in f["parameters"]]
            return lambda xs: body(dict(zip(ps, xs)))
        rules = [(r["patterns"], self.site(name, f["sites"], r["body"])) for r in f["rules"]]
        def go(xs):
            for i, (ps, body) in enumerate(rules):
                env = {}
                def ok(p, v):
                    if p[0] == "var": env[f"{name}.r{i}.{p[1]}"] = v; return True
                    return type(v) is Tag and v.c == p[1] and v.n == p[2] and (ok(p[3][0], v.v) if p[3] else v.v == ())
                if all(ok(p, v) for p, v in zip(ps, xs)): return body(env)
            raise RuntimeError("unmatched")
        return go
    def site(self, name, s, k):
        n = s[k]; op = n[0]; pay = self.pay; sub = lambda j: self.site(name, s, j)
        if op == "local":
            b = n[1]
            def f(e): pay(1, 0); return e[b]
        elif op == "literal":
            x = self.doc["pool"][n[1]]; x = () if type(x) is list else x
            def f(e): pay(1, 0); return x
        elif op == "let":
            a, b, key = sub(n[1]), sub(n[2]), name + "." + k
            def f(e): return b({**e, key: a(e)})
        elif op == "call":
            xs, g = [sub(j) for j in n[2]], n[1]
            def f(e):
                v = [x(e) for x in xs]; pay(1, 0); return self.fun[g](v)
        elif op == "tuple":
            xs = [sub(j) for j in n[1]]
            def f(e):
                v = tuple([x(e) for x in xs]); pay(sum(map(h, v)) + len(v) + 1, len(v) + 1); return v
        elif op == "case":
            x = sub(n[3])
            def f(e):
                v = x(e); pay(h(v) + 2, 2); return Tag(n[1], n[2], v)
        elif op == "case_of":
            x, arms, ch = sub(n[1]), {i: (sub(b), f"{name}.{k}.b{j}") for j, (i, b) in enumerate(n[3])}, n[2]
            assert n[4] is None
            def f(e):
                v = x(e)
                if type(v) is not Tag or v.c != ch: return NONE
                b, key = arms[v.n]; return b({**e, key: v.v})
        elif op == "length":
            x = sub(n[1])
            def f(e):
                v = x(e)
                if type(v) is not tuple: pay(h(v) + 1, 0); return NONE
                j = len(v); pay(1 + bl(j), bl(j)); return j
        elif op == "get":
            x, y = sub(n[1]), sub(n[2])
            def f(e):
                t = x(e); i = y(e)
                if type(t) is tuple and type(i) is int and i < len(t): pay(2 + bl(i), 0); return t[i]
                pay(h(t) + h(i) + 1, 0); return NONE
        elif op == "prim":
            x, y, o = sub(n[2][0]), sub(n[2][1]), n[1]
            def f(e):
                a = x(e); b = y(e)
                if type(a) is not int or type(b) is not int: pay(h(a) + h(b) + 1, 0); return NONE
                u, w = bl(a), bl(b); m = max(u, w); p = bl(2 * (u + w + 2))
                if o == "add": r = a + b; pay(u + w + 3 * (m + 1) + 4 * p, bl(r)); return r
                if o == "sub": r = a - b if a > b else 0; pay(2 * u + w + 4 * p + 2 * (m + 1), bl(r)); return r
                pay(u + w + 4 + 4 * p + (2 * m if u == w else 0), 2); return ORD[(a > b) - (a < b) + 1]
        else: raise ValueError(op)
        return f
# ---- oracle: not continued-fraction parity. +1 by chakravala; -1 by a square root of the +1 unit in Z[sqrt d].
def plus(d):
    a = isqrt(d); assert a * a != d
    # start near sqrt d
    m = a if d - a * a <= (a + 1) ** 2 - d else a + 1
    x, y, k = m, 1, m * m - d
    while k != 1:
        K = abs(k); r = next(t for t in range(K) if (x + t * y) % K == 0)       # m = r mod K makes K divide x+my
        base = r + ((a - r) // K) * K
        m = min((t for t in (base, base + K) if t > 0), key=lambda t: abs(t * t - d))
        x, y, k = (x * m + d * y) // K, (x + y * m) // K, (m * m - d) // k
    return x, y
def minus(d):
    x, y = plus(d)
    if (x - 1) % 2: return None
    p = isqrt((x - 1) // 2)
    if 2 * p * p != x - 1 or p == 0 or y % (2 * p): return None
    q = y // (2 * p); return (p, q) if p * p - d * q * q == -1 else None
def evidence(d):
    """a0 and rows. Coefficients from exact enclosing fractions of sqrt d; m, q from products of convergents."""
    a0 = isqrt(d); N = 40 + 12 * a0
    while True:
        s = isqrt(d << (2 * N)); lo, hi, D = s, s + 1, 1 << N
        def cf(p, q):
            while q: yield p // q; p, q = q, p % q
        co = []
        for u, v in zip(cf(lo, D), cf(hi, D)):
            if u != v: break
            co.append(u)
        A, B, A1, B1, rows = a0, 1, 1, 0, []
        for c in co[1:]:
            q = abs(A * A - d * B * B); m = abs(d * B * B1 - A * A1); rows.append((m, q, c))
            if q == 1: return a0, tuple(rows)
            A, B, A1, B1 = c * A + A1, c * B + B1, A, B
        N *= 2
def truth(v, memo={}):
    """The answer a correct checker gives: decided from the oracle alone."""
    no = "truth.0(⟨⟩)"
    if type(v) is not tuple or len(v) != 6 or any(type(z) is not int for z in v[:5]): return no
    d, x, y, mode, a0, per = v
    if mode > 2 or isqrt(d) ** 2 == d: return no
    if d not in memo: memo[d] = (plus(d), minus(d), evidence(d))
    p, m, ev = memo[d]
    return f"pell.{mode}(⟨⟩)" if (a0, per) == ev and (x, y) == (p, m, (0, 0) if m is None else None)[mode] else no
def certs(d):
    a0, per = evidence(d); m = minus(d)
    return [(d, *plus(d), 0, a0, per), (d, *m, 1, a0, per) if m else (d, 0, 0, 2, a0, per)]
def document(doc, v, W, C, key="t"):
    pool = dict(doc["pool"]); back = {(() if type(x) is list else x): k for k, x in pool.items()}
    n = {"pell": 3, "option": 2, "truth": 2, "order": 3}
    def put(v):
        if v in back: return back[v]
        e = v if type(v) is int else ["case", v.c, n[v.c], v.n, put(v.v)] if type(v) is Tag else ["tuple", [put(x) for x in v]]
        k = back[v] = f"i{len(pool)}"; pool[k] = e; return k
    top = put(v)
    return json.dumps({"batch": "R", "start": key, "context": {"admission": "a", "admission_map": "a", "build": "b",
        "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "p",
        "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool, "admissions": {"input": top},
        "offered": ["input"], "grant": {"W": W, "C": C}, "declarations": doc["declarations"], "program": doc["program"],
        "selection": ["main", "entry", 1], "builtin_pool": []}, separators=(",", ":"))
def big(f):
    import threading
    threading.stack_size(1 << 29); err = []
    def g():
        try: f()
        except BaseException as e: err.append(e); raise
    t = threading.Thread(target=g); t.start(); t.join(); sys.exit(1 if err else 0)
