"""Write start documents of edition 3 (and of the trial profile) from nested tuples.

An expression is one of
  "x"                      a name: parameter, let or branch variable in scope
  L(value)                 a literal; the value goes into the pool
  ("call", f, e, ...)      ("tup", e, ...)      ("case", choice, j, e)
  ("add"|"sub"|"cmp", a, b)   ("get", t, i)   ("len", t)   ("put", t, i, v)
  ("let", x, e, body)      ("of", e, choice, {j: (x, body)}, otherwise-or-None)
A value is an int, a tuple of values, or K(choice, j, value).
"""
import json
from collections import namedtuple
K = namedtuple("K", "choice j value")
L = namedtuple("L", "value")
UNIT = ()
COUNTS = {"option": 2, "order": 3, "truth": 2}

class Pool:
    def __init__(self, choices):
        self.entries, self.names, self.counts = {}, {}, {**COUNTS, **choices}
    def add(self, v):
        # iterative, since lists are deep; the key of a value is its entry
        done, stack = [], [(v, False)]
        while stack:
            x, ready = stack.pop()
            if type(x) is int: done.append(self.put(x)); continue
            if not ready:
                stack.append((x, True))
                stack += [(x.value, False)] if type(x) is K else [(y, False) for y in reversed(x)]
            elif type(x) is K:
                c = done.pop(); done.append(self.put(("case", x.choice, self.counts[x.choice], x.j, c)))
            else:
                n = len(x); kids = done[len(done)-n:] if n else []
                if n: del done[-n:]
                done.append(self.put(("tuple", tuple(kids))))
        return done[0]
    def put(self, node):
        if node not in self.names:
            name = f"v{len(self.names)}"; self.names[node] = name
            self.entries[name] = node if type(node) is int else ["tuple", list(node[1])] if node[0] == "tuple" else list(node)
        return self.names[node]

def definition(name, params, body, pool):
    sites = {}
    def new(node=None):
        s = f"s{len(sites)}"; sites[s] = node; return s
    def go(e, env):
        if type(e) is str: return new(["local", env[e]])
        if type(e) is L: return new(["literal", pool.add(e.value)])
        s, op = new(), e[0]
        if op == "call": sites[s] = ["call", e[1], [go(x, env) for x in e[2:]]]
        elif op == "tup": sites[s] = ["tuple", [go(x, env) for x in e[1:]]]
        elif op == "case": sites[s] = ["case", e[1], e[2], go(e[3], env)]
        elif op in ("add", "sub", "cmp"):
            sites[s] = ["prim", {"cmp": "compare"}.get(op, op), [go(e[1], env), go(e[2], env)]]
        elif op == "get": sites[s] = ["get", go(e[1], env), go(e[2], env)]
        elif op == "put": sites[s] = ["put", go(e[1], env), go(e[2], env), go(e[3], env)]
        elif op == "len": sites[s] = ["length", go(e[1], env)]
        elif op == "let": sites[s] = ["let", go(e[2], env), go(e[3], {**env, e[1]: f"{name}.{s}"})]
        elif op == "of":
            _, sub, choice, arms, other = e
            a = go(sub, env)
            bs = [[j, go(b, {**env, x: f"{name}.{s}.b{k}"})] for k, (j, (x, b)) in enumerate(arms.items())]
            sites[s] = ["case_of", a, choice, bs, None if other is None else go(other, env)]
        else: raise ValueError(op)
        return s
    root = go(body, {p: f"{name}.{p}" for p in params})
    return {"parameters": list(params), "root": root, "sites": sites}

def start(defs, entry, value, W, C, choices={}, profile="a3b-pair", name="t", selection=None):
    """defs: {name: (params, body)}"""
    pool = Pool(choices)
    program = {"entry": entry, "definitions": {d: definition(d, p, b, pool) for d, (p, b) in defs.items()}}
    ref = pool.add(value)
    return {"admissions": {"h": ref}, "batch": "LL", "builtin_pool": [],
            "context": {"admission": "A", "admission_map": "M", "build": "B",
                        "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
                        "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
            "declarations": [list(x) for x in choices.items()], "grant": {"W": W, "C": C}, "offered": ["h"],
            "pool": pool.entries, "program": program,
            "selection": selection or [entry, program["definitions"][entry]["root"], 1], "start": name}

def raw(doc): return json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
