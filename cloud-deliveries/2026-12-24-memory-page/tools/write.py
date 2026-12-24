"""A short way to write programs: nested tuples become the sites of a definition.

number or ("v", value) a literal · "x" a name · ("let", "a", e, e) · ("t", e…) a tuple · ("c", choice, j, e) a case
("of", e, choice, {j: (name, e)}, else or None) · ("call", f, e…) · (op, e, e) · ("both", op, e) one site for both positions
("len", e) · ("get", e, e).   A definition: (parameters, e), or [(heads, e), …] by rules, a head being a name or (choice, j[, head]).
A value: a number, a tuple of values, or ("#", choice, j, value).
"""
from page_test import start

COUNT = {"option": 2, "order": 3, "truth": 2}


def program(defs, x, L=None, W=10**9, C=10**9, schedule="no-external-interruption", profile="a4-live"):
    pool, known = {}, {}
    def value(v):
        if v not in known:
            if isinstance(v, int): e = v
            elif v and v[0] == "#": e = ["case", v[1], COUNT[v[1]], v[2], value(v[3])]
            else: e = ["tuple", [value(w) for w in v]]
            known[v] = f"v{len(known)}"
            pool[known[v]] = e
        return known[v]
    out = {}
    for d, body in defs.items():
        sites, rules = {}, isinstance(body, list)
        def put(e, env):
            name = f"s{len(sites)}"
            sites[name] = None
            if isinstance(e, int): node = ["literal", value(e)]
            elif isinstance(e, str): node = ["local", env[e]]
            elif e[0] == "v": node = ["literal", value(e[1])]
            elif e[0] == "let": node = ["let", put(e[2], env), put(e[3], {**env, e[1]: f"{d}.{name}"})]
            elif e[0] == "t": node = ["tuple", [put(c, env) for c in e[1:]]]
            elif e[0] == "c": node = ["case", e[1], e[2], put(e[3], env)]
            elif e[0] == "of":
                node = ["case_of", put(e[1], env), e[2], [[j, put(b, {**env, n: f"{d}.{name}.b{k}"})] for k, (j, (n, b)) in enumerate(e[3].items())],
                        None if e[4] is None else put(e[4], env)]
            elif e[0] == "call": node = ["call", e[1], [put(c, env) for c in e[2:]]]
            elif e[0] == "len": node = ["length", put(e[1], env)]
            elif e[0] == "get": node = ["get", put(e[1], env), put(e[2], env)]
            elif e[0] == "both": node = ["prim", e[1], [put(e[2], env)] * 2]
            else: node = ["prim", e[0], [put(e[1], env), put(e[2], env)]]
            sites[name] = node
            return name
        def head(h, r, env):
            if isinstance(h, str): env[h] = f"{d}.r{r}.{h}"; return ["var", h]
            return ["con", h[0], h[1], [head(h[2], r, env)] if len(h) > 2 else []]
        if rules:
            written = []
            for r, (heads, e) in enumerate(body):
                env = {}
                written.append({"patterns": [head(h, r, env) for h in heads], "body": put(e, env)})
            out[d] = {"parameters": [f"p{k}" for k in range(len(body[0][0]))], "rules": written, "sites": sites}
        else:
            ps, e = body
            out[d] = {"parameters": list(ps), "root": put(e, {p: f"{d}.{p}" for p in ps}), "sites": sites}
    label = value(x)
    doc = start(out, 0, L=L, W=W, C=C, schedule=schedule)
    doc["pool"], doc["admissions"] = pool, {"h": label}
    doc["context"]["descriptors"]["profile"] = profile
    return doc
