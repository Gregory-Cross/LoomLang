"""Reviewer's own interpreter for resolved E3 programs (values and prices written from EDITION.md E3-b), own polynomial algebra, own strict judge,
and a runner for the reference evaluator. Nothing here comes from the author's scripts."""
import json, subprocess, sys, threading
from fractions import Fraction as Fr
from math import gcd
from collections import namedtuple, Counter
sys.setrecursionlimit(200000); threading.stack_size(512 << 20)
Case = namedtuple("Case", "ch j v")
class T(tuple): pass   # not used for values; tuples are plain Python tuples, Case is told apart by its class
NONE = Case("option", 0, ())
OPS = ["add", "sub", "mul", "scale", "eval", "eq", "sos", "ns", "nestedadd", "nestedmul"]
class Unmatched(Exception): pass
class Cap(Exception): pass
def isnat(v): return type(v) is int
def istup(v): return type(v) is tuple
def bits(n): return max(1, n.bit_length())
def h(v): return bits(v) if type(v) is int else 1
class Machine:
    def __init__(self, prog, cap=3_000_000):
        self.defs = prog["program"]["definitions"]; self.m = [0, 0, 0]; self.cap = cap; self.rows = Counter(); self.reached = set()
        pool = prog["pool"]; memo = {}
        def val(l):
            if l not in memo:
                x = pool[l]
                memo[l] = x if type(x) is int else tuple(val(k) for k in x[1]) if x[0] == "tuple" else Case(x[1], x[3], val(x[4])) if x[0] == "case" else int(x[2][::-1], 2)
            return memo[l]
        self.val = val; self.code = {}
        for n, d in self.defs.items():
            if "rules" in d: self.code[n] = (d, [(r["patterns"], self.comp(n, d["sites"], r["body"])) for r in d["rules"]])
            else: self.code[n] = (d, self.comp(n, d["sites"], d["root"]))
    def pay(self, w, c):
        m = self.m; m[0] += w; m[1] += c; m[2] += 1
        if m[2] > self.cap: raise Cap()
    def match(self, p, v, env, pre):
        if p[0] == "var": env[pre + p[1]] = v; return True
        if not (type(v) is Case and v.ch == p[1] and v.j == p[2]): return False
        return self.match(p[3][0], v.v, env, pre) if p[3] else v.v == ()
    def call(self, n, args):
        d, code = self.code[n]
        if "rules" not in d: return code({n + "." + p: a for p, a in zip(d["parameters"], args)})
        for i, (pats, body) in enumerate(code):
            env = {}
            if all(self.match(p, a, env, "%s.r%d." % (n, i)) for p, a in zip(pats, args)): return body(env)
        raise Unmatched(n, args)
    def comp(self, dn, S, s):
        n = S[s]; k = n[0]; pay = self.pay; go = lambda x: self.comp(dn, S, x)
        if k == "local":
            b = n[1]
            def f(e): pay(1, 0); return e[b]
        elif k == "literal":
            v = self.val(n[1]); R = self.reached; key = (dn, s)
            def f(e): pay(1, 0); R.add(key); return v
        elif k == "let":
            i, b, key = go(n[1]), go(n[2]), dn + "." + s
            def f(e): e = dict(e, **{key: i(e)}); return b(e)
        elif k == "call":
            t, a = n[1], [go(x) for x in n[2]]
            def f(e): v = [x(e) for x in a]; pay(1, 0); return self.call(t, v)
        elif k == "tuple":
            a = [go(x) for x in n[1]]
            def f(e): v = tuple([x(e) for x in a]); pay(sum(map(h, v)) + len(v) + 1, len(v) + 1); return v
        elif k == "case":
            p, ch, j = go(n[3]), n[1], n[2]
            def f(e): v = p(e); pay(h(v) + 2, 2); return Case(ch, j, v)
        elif k == "prim":
            op, x, y = n[1], go(n[2][0]), go(n[2][1])
            def f(e):
                u = x(e); v = y(e)
                if not (isnat(u) and isnat(v)): pay(h(u) + h(v) + 1, 0); return NONE
                a, b = bits(u), bits(v); m = max(a, b); p = bits(2 * (a + b + 2))
                if op == "add": r = u + v; pay(a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(r)); return r
                if op == "sub": r = max(u - v, 0); pay(a + b + a + 4 * p + 2 * (m + 1), bits(r)); return r
                pay(a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2); return Case("order", (u > v) - (u < v) + 1, ())
        elif k == "length":
            x = go(n[1])
            def f(e):
                v = x(e)
                if not istup(v): pay(h(v) + 1, 0); return NONE
                pay(1 + bits(len(v)), bits(len(v))); return len(v)
        elif k == "get":
            x, y = go(n[1]), go(n[2])
            def f(e):
                t = x(e); i = y(e)
                if istup(t) and isnat(i) and i < len(t): pay(2 + bits(i), 0); return t[i]
                pay(h(t) + h(i) + 1, 0); return NONE
        elif k == "case_of":
            x, ch = go(n[1]), n[2]; key = dn + "." + s; el = go(n[4]) if n[4] is not None else None
            arms = {j: (key + ".b%d" % i, go(b)) for i, (j, b) in enumerate(n[3])}
            def f(e):
                v = x(e)
                if not (type(v) is Case and v.ch == ch): return NONE
                if v.j in arms: b, c = arms[v.j]; return c(dict(e, **{b: v.v}))
                return el(e)
        else: raise ValueError(n)
        return f
    def run(self, op, payload):
        self.m[:] = [0, 0, 0]; self.pay(1, 0)
        return self.call("main", [Case("pcmd", OPS.index(op), payload)])
# ---- own algebra and the strict reading of values ----
def zr(n): return Case("zrow", 0, n) if n >= 0 else Case("zrow", 1, -n - 1)
def fr(q): q = Fr(q); return (zr(q.numerator), q.denominator)
def lst(xs):
    v = ()
    for x in reversed(list(xs)): v = (x, v)
    return v
def enc(p): return lst((e, fr(c)) for e, c in sorted(p.items()))
def nenc(p, d=3):
    if d == 0: return fr(p[()])
    g = {}
    for e, c in sorted(p.items()): g.setdefault(e[0], {})[e[1:]] = c
    return lst((k, nenc(q, d - 1)) for k, q in g.items())
def clean(p): return {e: c for e, c in p.items() if c}
def padd(p, q, s=1):
    r = dict(p)
    for e, c in q.items(): r[e] = r.get(e, Fr(0)) + s * c
    return clean(r)
def pmul(p, q):
    r = {}
    for e, c in p.items():
        for f, d in q.items(): k = tuple(map(sum, zip(e, f))); r[k] = r.get(k, Fr(0)) + c * d
    return clean(r)
def psc(p, k): return clean({e: c * k for e, c in p.items()})
def pev(p, x):
    s = Fr(0)
    for e, c in p.items():
        for i in range(3): c = c * x[i] ** e[i]
        s += c
    return s
class Bad(Exception): pass
def need(b):
    if not b: raise Bad()
def items(v):
    out = []
    while v != ():
        need(istup(v) and len(v) == 2); out.append(v[0]); v = v[1]
    need(istup(v)); return out
def rfr(v):
    need(istup(v) and len(v) == 2); n, d = v
    need(type(n) is Case and n.ch == "zrow" and isnat(n.v) and isnat(d) and d > 0)
    a = n.v if n.j == 0 else -n.v - 1; need(gcd(a, d) == 1); return Fr(a, d)
def rpoly(v):
    p = {}; last = None
    for t in items(v):
        need(istup(t) and len(t) == 2); e, c = t
        need(istup(e) and len(e) == 3 and all(map(isnat, e))); need(last is None or last < e); last = e
        c = rfr(c); need(c != 0); p[e] = c
    return p
def judge(op, v):
    """what the checker must return: (0 or 1, reason)"""
    try:
        if op == "sos":
            need(istup(v) and len(v) == 2); f = rpoly(v[0]); its = []
            for it in items(v[1]):
                need(istup(it) and len(it) == 2); its.append((rfr(it[0]), rpoly(it[1])))
            s = {}
            for w, g in its: s = padd(s, psc(pmul(g, g), w))
            if s != f: return 0, "false"
            if any(w < 0 for w, _ in its): return 0, "true,negative-weight"
            if any(w == 0 for w, _ in its): return 0, "true,zero-weight"
            return 1, "true"
        s = {}
        for it in items(v): need(istup(it) and len(it) == 2); s = padd(s, pmul(rpoly(it[0]), rpoly(it[1])))
        return (1, "true") if s == {(0, 0, 0): 1} else (0, "false")
    except Bad: return 0, "malformed"
# ---- reference evaluator ----
def document(prog, op, payload, grant=(10**9, 10**9), start="x"):
    pool = dict(prog["pool"]); by = {}; cnt = dict(prog["declarations"]); cnt.update(option=2, order=3, truth=2)
    for l, x in pool.items(): by[() if x == ["tuple", []] else x] = l
    def put(v):
        if v in by: return by[v]
        x = v if isnat(v) else ["case", v.ch, cnt[v.ch], v.j, put(v.v)] if type(v) is Case else ["tuple", [put(k) for k in v]]
        l = "r%d" % len(pool); by[v] = l; pool[l] = x; return l
    root = put(Case("pcmd", OPS.index(op), payload))
    return {"batch": "R", "start": start, "context": {"admission": "r", "admission_map": "r", "build": "r", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
        "export": "b", "program": "r", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool, "admissions": {"i": root}, "offered": ["i"],
        "grant": {"W": grant[0], "C": grant[1]}, "declarations": prog["declarations"], "program": prog["program"], "selection": ["main", "entry", 1], "builtin_pool": prog["builtin_pool"]}
def show(v):
    return str(v) if isnat(v) else "%s.%d(%s)" % (v.ch, v.j, show(v.v)) if type(v) is Case else "⟨" + ",".join(map(show, v)) + "⟩"
def evaluator(ref, doc):
    """(exit, projection, last available pair); the stream is read line by line and dropped"""
    b = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode(); name = doc["batch"] + "/" + doc["start"]
    p = subprocess.Popen([ref, name, "ordinary", "program-stdin", str(len(b))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p.stdin.write(b); p.stdin.close(); last = prev = b""; ev = 0
    for l in p.stdout:
        prev, last = last, l
        ev += b'"commit":{' in l
    err = p.stderr.read(); rc = p.wait()
    if rc or not last: return rc, err.decode()[:200], None
    return rc, json.loads(last), json.loads(prev)
def big(f):
    """run f in a thread with a large stack"""
    r = []
    def g():
        try: r.append(f())
        except BaseException as e: r.append(e)
    t = threading.Thread(target=g); t.start(); t.join()
    if isinstance(r[0], BaseException): raise r[0]
    return r[0]
