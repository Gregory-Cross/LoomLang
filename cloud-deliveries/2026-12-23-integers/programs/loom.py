"""A small builder: Python expressions to a Loom start document.

An expression is: an int (a literal), a str (a name), or one of the forms below.
A definition is f(params, body), or f(params, [(patterns, body), ...]) with rules.
A pattern is a name, or (choice, number, pattern) with () for an empty payload.
"""
import json

class E(tuple): pass
def P(op, *a): return E(("prim", op, a))
def call(d, *a): return E(("call", d, a))
def T(*a): return E(("tuple", a))
def get(t, i): return E(("get", t, i))
def size(t): return E(("length", t))
def case(c, i, x): return E(("case", c, i, x))
def lit(v): return E(("lit", v))
def let(n, a, b): return E(("let", n, a, b))
def of(s, c, branches, other=None, bind="_"): return E(("of", s, c, branches, other, bind))

# Values: int, tuple, or V(choice, number, payload). A negative int is ["negative",n].
class V(tuple):
    def __new__(cls, c, i, x=()): return super().__new__(cls, (c, i, x))
NONE = V("option", 0)
CHOICES = {"option": 2, "order": 3, "truth": 2}

def f(params, body): return params.split(), body

def build(defs, value, profile, choices=(), grant=(10**8, 10**7), name="p"):
    count = {**CHOICES, **dict(choices)}
    pool, labels = {}, {}
    def put(v):
        key = repr((type(v).__name__, v))
        if key in labels: return labels[key]
        if type(v) is int: x = v if v >= 0 else ["negative", -v]
        elif type(v) is V: x = ["case", v[0], count[v[0]], v[1], put(v[2])]
        else: x = ["tuple", [put(y) for y in v]]
        l = labels[key] = f"n{v}".replace("-", "m") if type(v) is int and abs(v) < 1000 else f"v{len(labels)}"
        pool[l] = x
        return l
    out = {}
    for d, (params, body) in defs.items():
        sites = {}
        def go(x, env):
            s = f"e{len(sites)}"; sites[s] = None
            if type(x) is int: x = lit(x)
            if type(x) is str: r = ["local", f"{d}.{env[x]}"]
            else:
                k, *a = x
                if k == "lit": r = ["literal", put(a[0])]
                elif k in ("prim", "call"): r = [k, a[0], [go(y, env) for y in a[1]]]
                elif k == "tuple": r = [k, [go(y, env) for y in a[0]]]
                elif k == "get": r = [k, go(a[0], env), go(a[1], env)]
                elif k == "length": r = [k, go(a[0], env)]
                elif k == "case": r = [k, a[0], a[1], go(a[2], env)]
                elif k == "let": r = [k, go(a[1], env), go(a[2], {**env, a[0]: s})]
                elif k == "of":
                    subj, c, br, other, bind = a
                    r = ["case_of", go(subj, env), c,
                         [[i, go(b, {**env, bind: f"{s}.b{j}"})] for j, (i, b) in enumerate(br.items())],
                         None if other is None else go(other, env)]
            sites[s] = r
            return s
        if type(body) is list:
            rules = []
            for n, (pats, b) in enumerate(body):
                env = {}
                def pat(p):
                    if type(p) is str:
                        env[p] = f"r{n}.{p}"; return ["var", p]
                    return ["con", p[0], p[1], [] if p[2] == () else [pat(p[2])]]
                rules.append({"patterns": [pat(p) for p in pats], "body": None})
                rules[-1]["body"] = go(b, env)
            out[d] = {"parameters": params, "rules": rules, "sites": sites}
        else:
            root = go(body, {p: p for p in params})
            out[d] = {"parameters": params, "root": root, "sites": sites}
    inp = put(value)
    return {"batch": "int", "start": name, "context": {
        "admission": "A0", "admission_map": "M0", "build": "B0",
        "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
        "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"},
        "pool": pool, "admissions": {"input": inp}, "offered": ["input"],
        "grant": {"W": grant[0], "C": grant[1]}, "declarations": [list(c) for c in choices],
        "program": {"entry": "main", "definitions": out},
        "selection": ["main", "e0", 1], "builtin_pool": []}

def compact(x): return json.dumps(x, separators=(",", ":"), ensure_ascii=False)
def shape(doc):
    """[sites, definitions, bytes of the program member]"""
    d = doc["program"]["definitions"]
    return [sum(len(x["sites"]) for x in d.values()), len(d), len(compact(doc["program"]).encode())]
