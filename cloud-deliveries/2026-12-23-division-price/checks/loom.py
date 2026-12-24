"""Small helper: writes Loom programs as start documents of a4-pair and runs them on an evaluator."""
import json, subprocess, pathlib
def natural(x): return ["natural", max(1, x.bit_length()), bin(x)[2:][::-1]]
class Prog:
    """defs: name -> (params, expression). An expression: 'x' a name in scope, an int a literal, or a tuple whose head is an
    operation. ('let','x',A,B); ('if',S,choice,[(j,'y',B)..],E); ('call','f',..); ('tup',..); ('get',T,I); ('case',choice,j,A)."""
    def __init__(s, defs, declarations=()):
        s.pool, s.labels, s.defs, s.decl = {}, {}, {}, [list(d) for d in declarations]
        for name, (params, body) in defs.items():
            s.n, s.sites, s.name = 0, {}, name
            root = s.site(body, {p: f"{name}.{p}" for p in params})
            s.defs[name] = {"parameters": list(params), "root": root, "sites": s.sites}
    def value(s, v):
        k = json.dumps(v)
        if k in s.labels: return s.labels[k]
        if isinstance(v, int): w = natural(v)
        elif v[0] == "case": w = ["case", v[1], v[2], v[3], s.value(v[4])]
        else: w = ["tuple", [s.value(x) for x in v[1]]]
        l = s.labels[k] = f"v{len(s.labels)}"; s.pool[l] = w; return l
    def site(s, e, env):
        me = f"s{s.n}"; s.n += 1; s.sites[me] = None
        if isinstance(e, str): r = ["local", env[e]]
        elif isinstance(e, int): r = ["literal", s.value(e)]
        elif e[0] == "lit": r = ["literal", s.value(e[1])]
        elif e[0] == "let": a = s.site(e[2], env); r = ["let", a, s.site(e[3], {**env, e[1]: f"{s.name}.{me}"})]
        elif e[0] == "if":
            a = s.site(e[1], env); arms = [[j, s.site(b, {**env, x: f"{s.name}.{me}.b{i}"})] for i, (j, x, b) in enumerate(e[3])]
            r = ["case_of", a, e[2], arms, s.site(e[4], env) if len(e) > 4 else None]
        elif e[0] == "call": r = ["call", e[1], [s.site(x, env) for x in e[2:]]]
        elif e[0] == "tup": r = ["tuple", [s.site(x, env) for x in e[1:]]]
        elif e[0] == "get": r = ["get", s.site(e[1], env), s.site(e[2], env)]
        elif e[0] == "case": r = ["case", e[1], e[2], s.site(e[3], env)]
        elif e[0] == "len": r = ["length", s.site(e[1], env)]
        else: r = ["prim", e[0], [s.site(e[1], env), s.site(e[2], env)]]
        s.sites[me] = r; return me
    def start(s, value, name="s", W=10**15, C=10**12, entry="main"):
        l = s.value(value); d = s.defs[entry]
        return {"batch": "P", "start": name, "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
                "pool": s.pool, "admissions": {"h": l}, "offered": ["h"], "builtin_pool": [], "grant": {"W": W, "C": C}, "declarations": s.decl,
                "program": {"entry": entry, "definitions": s.defs}, "selection": [entry, d["root"], 1]}
def run(evaluator, doc, observer="ordinary"):
    data = (json.dumps(doc, separators=(",", ":"), ensure_ascii=False)+"\n").encode()
    p = subprocess.run([str(evaluator), f"{doc['batch']}/{doc['start']}", observer, "program-stdin", str(len(data))], input=data, capture_output=True)
    if p.returncode: raise SystemExit(f"{doc['start']}: exit {p.returncode} {p.stderr.decode()[:300]}")
    return p.stdout
