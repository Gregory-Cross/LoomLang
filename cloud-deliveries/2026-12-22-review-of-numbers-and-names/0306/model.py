"""My own reading of the program trees and prices of edition 3 (E3-b), and my own checker of tables. Library, not run alone.
Model(doc, fuel).run(table) -> (kind, answer, W, C, paid); kind: return, fuel, W or C (the grant ends), deep, bad (only for changed programs).
Tables: natural = int, tuple = tuple, case = ('case', name, number, payload) wrapped in Case."""
import itertools, sys
sys.setrecursionlimit(60000)
class Case(tuple): pass
NONE = Case(("option", 0, ()))
class Stop(Exception): pass
bits = lambda n: max(1, n.bit_length())
def h(v): return bits(v) if type(v) is int else 1
def isn(v): return type(v) is int
def ist(v): return type(v) is tuple
class Model:
    def __init__(s, doc, fuel=400000):
        s.doc, s.fuel, s.pool, s.fn = doc, fuel, {}, {}
        s.D = doc["program"]["definitions"]; s.gW, s.gC = doc["grant"]["W"], doc["grant"]["C"]
        for k in doc["pool"]: s.val(k)
    def val(s, k):
        if k not in s.pool:
            e = s.doc["pool"][k]
            s.pool[k] = e if isn(e) else tuple(s.val(x) for x in e[1]) if e[0] == "tuple" else Case((e[1], e[3], s.val(e[4])))
        return s.pool[k]
    def pay(s, w, c=0):
        if s.W + w > s.gW: raise Stop("W")
        if s.C + c > s.gC: raise Stop("C")
        s.W += w; s.C += c; s.paid += 1
        if s.paid > s.fuel: raise Stop("fuel")
    def comp(s, d, o):
        """one site -> function of the environment"""
        k, *a = s.D[d]["sites"][o]; f = lambda x: s.comp(d, x)
        if k == "literal":
            v = s.pool[a[0]]
            def g(e): s.pay(1); return v
        elif k == "local":
            n = a[0]
            def g(e): s.pay(1); return e[n]
        elif k == "let":
            i, b, n = f(a[0]), f(a[1]), "%s.%s" % (d, o)
            def g(e): return b({**e, n: i(e)})
        elif k == "case_of":
            sub, ch, br, el = f(a[0]), a[1], {t: (f(b), i) for i, (t, b) in enumerate(a[2])}, f(a[3]) if a[3] else None
            def g(e):
                v = sub(e)
                if type(v) is not Case or v[0] != ch: return NONE
                if v[1] in br: b, i = br[v[1]]; return b({**e, "%s.%s.b%d" % (d, o, i): v[2]})
                return el(e)
        elif k == "call":
            t, ar = a[0], [f(x) for x in a[1]]
            def g(e): v = [x(e) for x in ar]; s.pay(1); return s.call(t, v)
        elif k == "tuple":
            ar = [f(x) for x in a[0]]
            def g(e): v = tuple(x(e) for x in ar); s.pay(sum(map(h, v)) + len(v) + 1, len(v) + 1); return v
        elif k == "case":
            x = f(a[2])
            def g(e): v = x(e); s.pay(h(v) + 2, 2); return Case((a[0], a[1], v))
        elif k == "length":
            x = f(a[0])
            def g(e):
                v = x(e)
                if ist(v): n = len(v); s.pay(1 + bits(n), bits(n)); return n
                s.pay(h(v) + 1); return NONE
        elif k == "get":
            x, y = f(a[0]), f(a[1])
            def g(e):
                v, i = x(e), y(e); s.pay(h(v) + h(i) + 1)
                return v[i] if ist(v) and isn(i) and i < len(v) else NONE
        elif k == "prim":
            op, (x, y) = a[0], map(f, a[1])
            def g(e):
                u, v = x(e), y(e); p, q = h(u), h(v)
                if not (isn(u) and isn(v)): s.pay(p + q + 1); return NONE
                m, T = max(p, q), 4 * bits(2 * (p + q + 2))
                if op == "add": s.pay(p + q + m + 1 + T + 2 * (m + 1), bits(u + v)); return u + v
                if op == "sub": z = max(u - v, 0); s.pay(2 * p + q + T + 2 * (m + 1), bits(z)); return z
                s.pay(p + q + 3 + T + (1 + 2 * m if p == q else 1), 2); return Case(("order", (u > v) + (u >= v), ()))
        else: raise ValueError(k)
        return g
    def call(s, t, v):
        d = s.D[t]
        if "root" in d:
            if t not in s.fn: s.fn[t] = s.comp(t, d["root"])
            return s.fn[t]({"%s.%s" % (t, p): x for p, x in zip(d["parameters"], v)})
        for r in d["rules"]:                         # one-parameter rules: a constructor head over (), or a variable
            p = r["patterns"][0]
            if p[0] == "var" or (type(v[0]) is Case and v[0][:2] == (p[1], p[2])): return s.comp(t, r["body"])({})
        raise Stop("unmatched")
    def run(s, table):
        s.W = s.C = s.paid = 0
        try: s.pay(1); r = ("return", s.call(s.doc["program"]["entry"], [table]))
        except Stop as x: r = (str(x), None)
        except RecursionError: r = ("deep", None)
        except (KeyError, TypeError): r = ("bad", None)
        return r + (s.W, s.C, s.paid)
FOUR = list(itertools.combinations(range(17), 4))
def fours(t):
    """[four-sets with all 0, with all 1], read above the diagonal"""
    n = [0, 0]
    for a, b, c, d in FOUR:
        x = t[a][b]
        if t[a][c] == x and t[a][d] == x and t[b][c] == x and t[b][d] == x and t[c][d] == x: n[x] += 1
    return n
def right(t):
    """my own checker: the definition, nothing about sums"""
    if type(t) is not tuple or len(t) != 17: return 0
    if any(type(r) is not tuple or len(r) != 17 or any(type(x) is not int or x not in (0, 1) for x in r) for r in t): return 0
    if any(t[i][i] or t[i][j] != t[j][i] for i in range(17) for j in range(17)): return 0
    return int(fours(t) == [0, 0])
def paley():
    q = {x * x % 17 for x in range(1, 17)}
    return tuple(tuple(int((i - j) % 17 in q) for j in range(17)) for i in range(17))
def with_table(doc, table, name="t"):
    """the same document with another table, catalogue entries kept distinct"""
    base = {k: v for k, v in doc["pool"].items() if isn(v) or v[0] == "case"}; empty = doc["builtin_pool"][0]; base[empty] = ["tuple", []]
    seen = {v: k for k, v in base.items() if isn(v)}; seen[()] = empty; seen[NONE] = "none"; pool = dict(base)
    def put(v):
        if v in seen: return seen[v]
        if isn(v): e = v
        elif type(v) is Case: e = ["case", v[0], 2 if v[0] == "option" else 3, v[1], put(v[2])]
        else: e = ["tuple", [put(x) for x in v]]
        seen[v] = "x%d" % len(seen); pool[seen[v]] = e; return seen[v]
    lab = put(table); return {**doc, "start": name, "pool": pool, "admissions": {"input": lab}}
