"""The 33 templates and 32 value samples of the panel, written again from my reading of the author's panel.py, as whole start documents.
Own notation: an expression is a tuple; sites are numbered after their children, so no site name agrees with the author's by design.
('n', v) literal, ('v', x) local, ('t', e..) tuple, ('k', choice, j, e) case, ('of', e, choice, [(j, x, e)..], else), ('let', x, e, e), ('call', f, e..).
A definition is (parameters, expression) or (parameters, [(patterns, expression)..]); a pattern is a name, or (choice, j) or (choice, j, pattern).
A value is a number, ('T', v..) or (choice, j, v)."""
import json, random

COUNT = {"a": 2, "b": 2, "option": 2}
def chain(d, v):
    x = ("a", 1, v)
    for _ in range(d): x = ("a", 0, x)
    return x

def templates(v=7, w=9):
    p = ("v", "p"); lit = lambda x: ("n", x); a = lambda j, *q: ("a", j, *q)
    out = []
    def one(name, value, body): out.append((name, value, {"main": (["p"], body)}))
    def two(name, value, body, **defs): out.append((name, value, {"main": (["p"], body), **defs}))
    mapped = ("of", p, "a", [(1, "u", lit(w)), (0, "z", ("v", "z"))], None)
    one("A-map", a(0, v), mapped); one("A-other-map", a(1, v), mapped)
    orelse = ("of", p, "a", [(0, "x", ("v", "x"))], lit(w))
    one("A-else", a(1, v), orelse); one("A-outside-nat", v, orelse); one("A-outside-tuple", ("T", v), orelse); one("A-outside-choice", ("b", 0, v), orelse)
    one("A-nested", a(0, ("b", 0, v)), ("of", p, "a", [(0, "o", ("of", ("v", "o"), "b", [(0, "i", ("t", ("v", "o"), ("v", "i"))), (1, "i", lit(w))], None)), (1, "o", lit(w))], None))
    one("A-subject-built", v, ("of", ("k", "a", 0, p), "a", [(0, "x", ("v", "x")), (1, "y", lit(w))], None))
    one("A-body-built", a(0, v), ("of", p, "a", [(0, "x", ("k", "b", 0, ("v", "x"))), (1, "y", lit(w))], None))
    one("A-same-value", a(0, v), ("of", p, "a", [(1, "x", lit(v)), (0, "y", ("let", "z", lit(v), ("v", "z")))], None))
    two("A-none-arg", ("b", 0, v), ("call", "id", ("of", p, "a", [(0, "x", ("v", "x")), (1, "y", ("v", "y"))], None)), id=(["p"], p))
    f = ("call", "f", p)
    two("R-first", a(0, v), f, f=(["p"], [(["x"], lit(v)), ([a(0, "y")], lit(w))]))
    two("R-partial", a(1, v), ("call", "f", lit(w), p), f=(["u", "v"], [(["x", a(0, "z")], ("v", "x")), (["x", a(1, "z")], ("v", "z"))]))
    two("R-nested", a(0, ("b", 1, v)), f, f=(["p"], [([a(0, ("b", 0, "z"))], lit(w)), ([a(0, ("b", 1, "z"))], ("v", "z"))]))
    bare = (["p"], [([a(0)], lit(v)), (["x"], lit(w))])
    two("R-empty", a(0, ("T",)), f, f=bare); two("R-nonempty", a(0, v), f, f=bare)
    two("R-failure", ("b", 0, v), ("t", ("call", "f", p, lit(w)), lit(v)), f=(["u", "v"], [([a(0, "x"), "y"], ("v", "x"))]))
    two("R-repeat", v, ("call", "f", p, p), f=(["u", "v"], [(["x", "y"], ("t", ("v", "x"), ("v", "y")))]))
    partial = (["p"], [([a(0, "z")], ("v", "z"))])
    two("R-subject-failure", ("b", 0, v), ("of", f, "a", [(0, "x", ("v", "x")), (1, "y", lit(w))], None), f=partial)
    two("R-arg-failure", ("b", 1, v), ("call", "g", f, lit(w)), f=partial, g=(["u", "v"], ("v", "v")))
    two("R-kind", v, f, f=(["p"], [([a(0, "z")], ("v", "z")), (["q"], lit(w))]))
    for d in range(4):
        two(f"T-select-{d}", chain(d, v), f, f=(["p"], ("of", p, "a", [(0, "s", ("call", "f", ("v", "s"))), (1, "b", ("v", "b"))], None)))
        two(f"T-rule-{d}", chain(d, v), f, f=(["p"], [([a(0, "x")], ("let", "n", ("v", "x"), ("call", "f", ("v", "n")))), ([a(1, "z")], ("v", "z"))]))
    two("T-nontail", chain(2, v), f, f=(["p"], ("of", p, "a", [(0, "s", ("t", ("call", "f", ("v", "s")))), (1, "b", ("v", "b"))], None)))
    two("T-fail", a(0, ("b", 0, v)), f, f=(["p"], [([a(0, "x")], ("call", "f", ("v", "x"))), ([a(1, "z")], ("v", "z"))]))
    two("T-creator", chain(1, v), ("call", "g", f), g=(["p"], p), f=(["p"], ("of", p, "a", [(0, "s", ("let", "y", ("v", "s"), ("call", "f", ("v", "y")))), (1, "b", ("v", "b"))], None)))
    two("T-two-args", chain(2, v), ("call", "f", p, lit(w)), f=(["p", "q"], [([a(0, "x"), "y"], ("call", "f", ("v", "x"), ("v", "y"))), ([a(1, "x"), "y"], ("t", ("v", "x"), ("v", "y")))]))
    return out

def document(name, value, defs, W=32, C=8, selection=("main", "entry", 1), declarations=None):
    pool, seen = {}, {}
    def put(x):
        if x in seen: return seen[x]
        e = x if isinstance(x, int) else ["tuple", [put(y) for y in x[1:]]] if x[0] == "T" else ["case", x[0], COUNT[x[0]], x[1], put(x[2])]
        seen[x] = f"c{len(pool)}"; pool[seen[x]] = e
        return seen[x]
    offered = put(value); empty = put(("T",)); none = put(("option", 0, ("T",)))
    out = {}
    for d, (params, body) in defs.items():
        sites = {}
        def new(): return f"n{len(sites)}"
        def walk(e, env):
            op, *r = e
            if op == "of":   # a binder needs the site's own name first
                me = new(); sites[me] = None
                arms = [[j, walk(b, {**env, x: f"{d}.{me}.b{k}"})] for k, (j, x, b) in enumerate(r[2])]
                sites[me] = ["case_of", walk(r[0], env), r[1], arms, None if r[3] is None else walk(r[3], env)]; return me
            if op == "let":
                me = new(); sites[me] = None
                sites[me] = ["let", walk(r[1], env), walk(r[2], {**env, r[0]: f"{d}.{me}"})]; return me
            node = (["literal", put(r[0])] if op == "n" else ["local", env[r[0]]] if op == "v" else ["tuple", [walk(x, env) for x in r]] if op == "t"
                    else ["case", r[0], r[1], walk(r[2], env)] if op == "k" else ["call", r[0], [walk(x, env) for x in r[1:]]])
            me = new(); sites[me] = node; return me
        entry = {"parameters": params, "sites": sites}
        if isinstance(body, list):
            def pat(q, names):
                if isinstance(q, str): names.append(q); return ["var", q]
                return ["con", q[0], q[1], [pat(x, names) for x in q[2:]]]
            entry["rules"] = []
            for k, (heads, e) in enumerate(body):
                names = []; ps = [pat(q, names) for q in heads]
                entry["rules"].append({"patterns": ps, "body": walk(e, {x: f"{d}.r{k}.{x}" for x in names})})
        else: entry["root"] = walk(body, {x: f"{d}.{x}" for x in params})
        out[d] = entry
    return {"batch": "0237-review", "start": name, "context": {"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
            "export": "b", "program": "P-" + name, "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool, "admissions": {"h": offered}, "offered": ["h"],
            "grant": {"W": W, "C": C}, "declarations": declarations or {"a": 2, "b": 2}, "program": {"entry": "main", "definitions": out}, "selection": list(selection), "builtin_pool": [empty, none]}

def panel():
    base = templates()
    assert len(base) == 33 == len({n for n, *_ in base})
    out = [document(*t) for t in base]
    rng = random.Random(23720261222)  # the author's seed and order of draws: v from 1..15, then w from 16..31
    for k in range(32):
        v = rng.randint(1, 15); w = rng.randint(16, 31)
        name, value, defs = templates(v, w)[k]
        out.append(document(f"sample-{k:02}-{name}", value, defs))
    return out
