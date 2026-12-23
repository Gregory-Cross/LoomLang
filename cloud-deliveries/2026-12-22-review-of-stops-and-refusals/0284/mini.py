"""Reviewer's own small machine: builds E3 documents from nested expressions and prices them itself.
Expressions: ("lit",value) ("loc",name) ("let",name,init,body) ("call",f,[args]) ("tup",[..]) ("case",choice,j,e)
("of",subject,choice,[(j,name,body)..],else) ("add"|"sub"|"compare",l,r) ("len",e) ("get",t,i)
and, NOT in edition 3: ("and"|"xor"|"shr",l,r) ("width",e) ("low",e).
Values: int, tuple of values, ("#",choice,count,j,payload)."""
import json, sys
from prices import *
sys.setrecursionlimit(20000)
COUNT = {"option": 2, "order": 3, "truth": 2, "list": 2, "k": 9}
def case(ch, j, v=()): return ("#", ch, COUNT[ch], j, v)
NONE = case("option", 0)
def isnat(v): return isinstance(v, int)
def iscase(v): return isinstance(v, tuple) and len(v) == 5 and v[0] == "#"
def istup(v): return isinstance(v, tuple) and not iscase(v)
def h(v): return bits(v) if isnat(v) else 1
ALT = False   # True: price width as (a+u,u), the generic argument contribution
def ex_and(x, y):
    a, b = bits(x), bits(y); m = max(a, b); return a + b + min(a, b) + 4 * p_(a, b) + 2 * (m + 1), bits(x & y), x & y
def ex_xor(x, y):
    a, b = bits(x), bits(y); m = max(a, b); return a + b + m + 4 * p_(a, b) + 2 * (m + 1), bits(x ^ y), x ^ y
def ex_shr(x, n):
    a, b = bits(x), bits(n); L = 0 if b == 1 else 2 ** (b - 1); R = max(1, a - L)
    return a + b + R + 4 * bits(2 * (a + 2)) + (b if b <= bits(a) else 0) + R, max(1, a - n), x >> n
def ex_width(x):
    a = bits(x); u = bits(a); return (a if ALT else 1) + u, u, a
def ex_low(x):
    a = bits(x); i = next((i for i in range(a) if x >> i & 1), a)
    return a + bits(a) + 4 * bits(2 * (a + 2)) + 2 * (a + 1), bits(i), i
class Machine:
    def __init__(s, defs): s.defs = defs; s.w = s.c = s.n = s.prims = 0; s.events = []
    def pay(s, row, w, c): s.w += w; s.c += c; s.n += 1; s.events.append((row, w, c))
    def start(s, entry, arg):
        s.pay("entry", 1, 0); ps, body = s.defs[entry]; return s.ev(body, {ps[0]: arg})
    def ev(s, e, env):
        k = e[0]
        if k == "lit": s.pay("literal", 1, 0); return e[1]
        if k == "loc": s.pay("local", 1, 0); return env[e[1]]
        if k == "let": v = s.ev(e[2], env); return s.ev(e[3], {**env, e[1]: v})
        if k == "call":
            a = [s.ev(x, env) for x in e[2]]; s.pay("call", 1, 0); ps, body = s.defs[e[1]]; return s.ev(body, dict(zip(ps, a)))
        if k == "tup":
            f = tuple(s.ev(x, env) for x in e[1]); s.pay("tuple", sum(map(h, f)) + len(f) + 1, len(f) + 1); return f
        if k == "case": v = s.ev(e[3], env); s.pay("case", h(v) + 2, 2); return case(e[1], e[2], v)
        if k == "of":
            v = s.ev(e[1], env)
            if not (iscase(v) and v[1] == e[2]): return NONE
            for j, name, body in e[3]:
                if j == v[3]: return s.ev(body, {**env, name: v[4]})
            return s.ev(e[4], env)
        s.prims += k != "get"
        if k in ("add", "sub", "compare"):
            x, y = s.ev(e[1], env), s.ev(e[2], env)
            if not (isnat(x) and isnat(y)): s.pay(k, h(x) + h(y) + 1, 0); return NONE
            (w, c), r = dict(add=add, sub=sub, compare=compare)[k](x, y); s.pay(k, w, c)
            return case("order", r) if k == "compare" else r
        if k == "len":
            t = s.ev(e[1], env)
            if not istup(t): s.pay("length", h(t) + 1, 0); return NONE
            (w, c), r = length(len(t)); s.pay("length", w, c); return r
        if k == "get":
            t, i = s.ev(e[1], env), s.ev(e[2], env)
            if istup(t) and isnat(i) and i < len(t): s.pay("get", 2 + bits(i), 0); return t[i]
            s.pay("get", h(t) + h(i) + 1, 0); return NONE
        args = [s.ev(x, env) for x in e[1:]]
        w, c, r = {"and": ex_and, "xor": ex_xor, "shr": ex_shr, "width": ex_width, "low": ex_low}[k](*args)
        s.pay(k, w, c); return r
def text(v):
    if isnat(v): return str(v)
    if iscase(v): return "%s.%d(%s)" % (v[1], v[3], text(v[4]))
    return "⟨" + ",".join(map(text, v)) + "⟩"
def document(start, defs, entry, arg, grant, sample=None, profile="a3a-pair", binary=(), schedule="no-external-interruption"):
    pool, label = {}, {}
    def put(v):
        if v in label: return label[v]
        if isnat(v): ent = ["natural", bits(v), bin(v)[2:][::-1]] if v in binary else v
        elif iscase(v): ent = ["case", v[1], v[2], v[3], put(v[4])]
        else: ent = ["tuple", [put(x) for x in v]]
        label[v] = "v%d" % len(label); pool[label[v]] = ent; return label[v]
    empty, none = put(()), put(NONE); used = set()
    out = {}
    for name, (ps, body) in defs.items():
        sites = {}
        def put_site(e, env):
            k, me = e[0], "s%d" % len(sites); sites[me] = None
            r = lambda x, en=env: put_site(x, en)
            if k == "lit": n = ["literal", put(e[1])]
            elif k == "loc": n = ["local", env[e[1]]]
            elif k == "let": i = r(e[2]); n = ["let", i, r(e[3], {**env, e[1]: name + "." + me})]
            elif k == "call": n = ["call", e[1], [r(x) for x in e[2]]]
            elif k == "tup": n = ["tuple", [r(x) for x in e[1]]]
            elif k == "case": used.add(e[1]); n = ["case", e[1], e[2], r(e[3])]
            elif k == "of":
                used.add(e[2]); q = r(e[1])
                n = ["case_of", q, e[2], [[j, r(b, {**env, nm: "%s.%s.b%d" % (name, me, z)})] for z, (j, nm, b) in enumerate(e[3])], r(e[4]) if e[4] else None]
            elif k in ("add", "sub", "compare"): n = ["prim", k, [r(e[1]), r(e[2])]]
            elif k == "len": n = ["length", r(e[1])]
            elif k == "get": n = ["get", r(e[1]), r(e[2])]
            else: raise ValueError("not in edition 3: " + k)
            sites[me] = n; return me
        root = put_site(body, {p: name + "." + p for p in ps})
        out[name] = {"parameters": list(ps), "root": root, "sites": sites}
    a = put(arg)
    names = sorted({v[1] for v in label if iscase(v)} | used)
    return {"batch": "R0284", "start": start,
            "context": {"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
                        "export": "b", "program": "P0", "schedule": schedule, "scope": "serial-root"},
            "pool": pool, "admissions": {"h0": a}, "offered": ["h0"], "grant": {"W": grant[0], "C": grant[1]},
            "declarations": [[c, COUNT[c]] for c in names if c not in ("option", "order", "truth")],
            "program": {"entry": entry, "definitions": out}, "selection": sample or [entry, out[entry]["root"], 1], "builtin_pool": [empty, none]}
