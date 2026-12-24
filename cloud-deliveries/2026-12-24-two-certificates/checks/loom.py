"""Write a Loom program in Python, make a start of it, run it on the evaluator, and give back how it ended, what it paid, how long the record was.
Values: int, tuple, ('case', choice, number, payload)."""
import json, os, subprocess, sys, time, resource
EV = os.environ.get("EV", os.path.join(os.environ.get("S", "."), "loom-linux/evaluator"))
class Def:
    def __init__(self, name, params, root=None, rules=None): self.name, self.params, self.root, self.rules = name, params.split(), root, rules
def V(n): return ("v", n)
def K(x): return ("k", x)
def lift(e): return V(e) if isinstance(e, str) else K(e) if isinstance(e, int) else e
def P(op, a, b): return ("prim", op, lift(a), lift(b))
def add(a, b): return P("add", a, b)
def sub(a, b): return P("sub", a, b)
def mul(a, b): return P("mul", a, b)
def get(a, i): return ("get", lift(a), lift(i))
def length(a): return ("length", lift(a))
def tup(*a): return ("tuple", [lift(x) for x in a])
def call(f, *a): return ("call", f, [lift(x) for x in a])
def let(n, a, b): return ("let", n, lift(a), lift(b))
def cmp(a, b, less=None, equal=None, more=None, other=None):
    arms = [(j, lift(x)) for j, x in enumerate((less, equal, more)) if x is not None]
    return ("case_of", P("compare", a, b), "order", arms, None if other is None else lift(other))
def eq(a, b, y, n): return cmp(a, b, equal=y, other=n)
def lt(a, b, y, n): return cmp(a, b, less=y, other=n)
class Pool:
    def __init__(self): self.pool, self.by = {}, {}
    def put(self, v, name=None):
        if isinstance(v, list): v = tuple(v)
        if v in self.by: return self.by[v]
        if isinstance(v, int): node = v; name = name or f"n{v}"
        elif len(v) == 4 and v[0] == "case": node = ["case", v[1], {"option": 2, "order": 3, "truth": 2}[v[1]], v[2], self.put(v[3])]; name = name or f"{v[1]}{v[2]}" if v[3] == () else name
        else: node = ["tuple", [self.put(x) for x in v]]; name = "empty" if v == () else name
        name = name if name and len(name) < 9 and name not in self.pool else f"x{len(self.pool)}"
        self.pool[name] = node; self.by[v] = name; return name
def build(defs, pool):
    out = {}
    for d in defs:
        sites = {}
        def go(e, env):
            s = f"s{len(sites)}"; sites[s] = None; k = e[0]
            if k == "v": n = ["local", env[e[1]]]
            elif k == "k": n = ["literal", pool.put(e[1])]
            elif k == "prim": n = ["prim", e[1], [go(e[2], env), go(e[3], env)]]
            elif k == "get": n = ["get", go(e[1], env), go(e[2], env)]
            elif k == "length": n = ["length", go(e[1], env)]
            elif k == "tuple": n = ["tuple", [go(x, env) for x in e[1]]]
            elif k == "call": n = ["call", e[1], [go(x, env) for x in e[2]]]
            elif k == "let": a = go(e[2], env); n = ["let", a, go(e[3], {**env, e[1]: f"{d.name}.{s}"})]
            elif k == "case_of": a = go(e[1], env); n = ["case_of", a, e[2], [[j, go(b, env)] for j, b in e[3]], None if e[4] is None else go(e[4], env)]
            sites[s] = n; return s
        if d.rules:
            rules = []
            for i, (pats, body) in enumerate(d.rules):
                env = {p: f"{d.name}.r{i}.{p}" for p in pats if isinstance(p, str)}
                rules.append({"patterns": [["var", p] if isinstance(p, str) else ["con", p[0], p[1], []] for p in pats], "body": go(lift(body), env)})
            out[d.name] = {"parameters": d.params, "rules": rules, "sites": sites}
        else:
            r = go(lift(d.root), {p: f"{d.name}.{p}" for p in d.params}); out[d.name] = {"parameters": d.params, "root": r, "sites": sites}
    return {"entry": defs[-1].name, "definitions": out}
def program(defs):
    p = Pool(); g = build(defs, p); return {"declarations": [], "builtin_pool": [], "pool": p.pool, "program": g}
def start(t, value, W=10**11, C=10**10):
    p = Pool(); p.pool = dict(t["pool"])
    def dec(k):
        v = p.pool[k]; return v if isinstance(v, int) else tuple(map(dec, v[1])) if v[0] == "tuple" else ("case", v[1], v[3], dec(v[4]))
    p.by = {dec(k): k for k in p.pool}; root = p.put(value)
    return {"batch": "t", "start": "s", "context": {"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"},
        "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": p.pool, "admissions": {"i": root}, "offered": ["i"], "builtin_pool": t["builtin_pool"],
        "grant": {"W": W, "C": C}, "declarations": t["declarations"], "program": t["program"], "selection": [t["program"]["entry"], "entry", 1]}
def run(t, value, W=10**11, C=10**10, limit=2 * 10**9, seconds=60):
    b = json.dumps(start(t, value, W, C), separators=(",", ":")).encode(); t0 = time.monotonic()
    p = subprocess.Popen([EV, "t/s", "ordinary", "program-stdin", str(len(b))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    import threading
    threading.Thread(target=lambda: (p.stdin.write(b), p.stdin.close()), daemon=True).start()
    timer = threading.Timer(seconds, p.kill); timer.start(); n = lines = 0; last = prev = b""
    for l in p.stdout:
        n += len(l); lines += 1; prev, last = last if b'"committed_pair"' in last else prev, l
        if n > limit: p.kill(); timer.cancel(); return dict(end="CAP", bytes=n, lines=lines)
    timer.cancel(); p.wait(); err = p.stderr.read()
    if p.returncode or not last: return dict(end="REFUSED" if last else "BROKEN", why=(last[-300:] or err[-300:]).decode("utf-8", "replace"), bytes=n, code=p.returncode)
    r = json.loads(last)
    if "projection" not in r: return dict(end="REFUSED", why=last[:300].decode())
    q = r["projection"]; e = next((k, q[k]) for k in ("result", "stop", "failure") if k in q); paid = json.loads(prev)["committed_pair"] if prev else [0, 0]
    return dict(end=e[1] if e[0] == "result" else e, paid=paid, lines=lines, bytes=n, s=round(time.monotonic() - t0, 2))
def runs(jobs, n=4):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(n) as ex: return list(ex.map(lambda j: run(*j[0], **j[1]) if isinstance(j[1], dict) else run(*j), jobs))
