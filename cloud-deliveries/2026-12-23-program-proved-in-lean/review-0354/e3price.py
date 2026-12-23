"""Reviewer's own accounting interpreter for E3 programs (written from EDITION.md, E3-a to E3-c), and tools.
A resolved program is translated to Python functions; each returns (value, work, construction, events).
Values: natural = int, tuple = tuple, case = Case(name, number, payload). No budget: a run is priced to its end."""
import json, subprocess, sys, tempfile, os
sys.setrecursionlimit(1_000_000)

class Case(tuple):
    __slots__ = ()
NONE = Case(("option", 0, ()))
ORDER = [Case(("order", i, ())) for i in range(3)]
class Unmatched(Exception): pass

def bits(x): return x.bit_length() or 1
def h(x): return bits(x) if type(x) is int else 1

def add(x, y):
    if type(x) is not int or type(y) is not int: return NONE, h(x) + h(y) + 1, 0
    a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
    return x + y, a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(x + y)
def sub(x, y):
    if type(x) is not int or type(y) is not int: return NONE, h(x) + h(y) + 1, 0
    a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2)); r = max(x - y, 0)
    return r, a + b + a + 4 * p + 2 * (m + 1), bits(r)
def compare(x, y):
    if type(x) is not int or type(y) is not int: return NONE, h(x) + h(y) + 1, 0
    a, b = bits(x), bits(y); p = bits(2 * (a + b + 2))
    return ORDER[(x > y) - (x < y) + 1], a + b + 3 + 4 * p + 1 + (2 * a if a == b else 0), 2
def length(t):
    if type(t) is not tuple: return NONE, h(t) + 1, 0
    return len(t), 1 + bits(len(t)), bits(len(t))
def get(t, i):
    if type(t) is tuple and type(i) is int and i < len(t): return t[i], 2 + bits(i), 0
    return NONE, h(t) + h(i) + 1, 0

def load(program, pool, drop_memo=()):
    """Translate. Pure functions of small arguments are memoised (their price is a function of the arguments)."""
    def value(label):
        v = pool[label]
        if type(v) is int: return v
        if v[0] == "tuple": return tuple(value(x) for x in v[1])
        if v[0] == "case": return Case((v[1], v[3], value(v[4])))
        raise ValueError(v)
    env = dict(Case=Case, NONE=NONE, add=add, sub=sub, compare=compare, length=length, get=get, h=h, Unmatched=Unmatched, tuple=tuple)
    memo = {"mixed", "add", "cmp", "ladder", "nmul", "mulmix", "mul", "z_isnat", "z_order_nat", "z_order_eq", "z_isint"}
    text = []
    for name, d in program["definitions"].items():
        params = d["parameters"]; n = [0]; out = []
        def fresh():
            n[0] += 1; return f"t{n[0]}"
        def ex(s, sc, ind):
            """Write the lines for site s at indent ind; return the variable with its value."""
            node = d["sites"][s]; k = node[0]; pad = " " * ind; t = fresh()
            if k == "local":
                out.append(f"{pad}{t}={sc[node[1]]};w+=1;e+=1")
            elif k == "literal":
                c = f"L{len(env)}"; env[c] = value(node[1]); out.append(f"{pad}{t}={c};w+=1;e+=1")
            elif k == "let":
                a = ex(node[1], sc, ind); r = ex(node[2], {**sc, f"{name}.{s}": a}, ind); out.append(f"{pad}{t}={r}")
            elif k == "call":
                a = [ex(x, sc, ind) for x in node[2]]
                out.append(f"{pad}{t},x,y,z=f_{node[1]}({','.join(a)});w+=x+1;c+=y;e+=z+1")
            elif k == "tuple":
                a = [ex(x, sc, ind) for x in node[1]]
                out.append(f"{pad}{t}=({''.join(x+',' for x in a)});w+={len(a)+1}{''.join(f'+h({x})' for x in a)};c+={len(a)+1};e+=1")
            elif k == "case":
                a = ex(node[3], sc, ind); out.append(f"{pad}{t}=Case(({node[1]!r},{node[2]},{a}));w+=h({a})+2;c+=2;e+=1")
            elif k in ("prim", "length", "get"):
                op, args = (node[1], node[2]) if k == "prim" else (k, node[1:])
                a = [ex(x, sc, ind) for x in args]
                out.append(f"{pad}{t},x,y={op}({','.join(a)});w+=x;c+=y;e+=1")
            elif k == "case_of":
                a = ex(node[1], sc, ind)
                out.append(f"{pad}if type({a}) is not Case or {a}[0]!={node[2]!r}: {t}=NONE")
                for i, (j, b) in enumerate(node[3]):
                    v = fresh(); out.append(f"{pad}elif {a}[1]=={j}:"); out.append(f"{pad} {v}={a}[2]")
                    r = ex(b, {**sc, f"{name}.{s}.b{i}": v}, ind + 1); out.append(f"{pad} {t}={r}")
                if node[4] is not None:
                    out.append(f"{pad}else:"); r = ex(node[4], sc, ind + 1); out.append(f"{pad} {t}={r}")
            else: raise ValueError(k)
            return t
        head = f"def f_{name}({','.join('p%d' % i for i in range(len(params)))}):"
        out.append(" w=c=e=0")
        if "root" in d:
            r = ex(d["root"], {f"{name}.{p}": f"p{i}" for i, p in enumerate(params)}, 1); out.append(f" return {r},w,c,e")
        else:
            for ri, rule in enumerate(d["rules"]):
                conds, sc = [], {}
                def pat(p, path):
                    if p[0] == "var": sc[f"{name}.r{ri}.{p[1]}"] = path
                    else:
                        conds.append(f"type({path}) is Case and {path}[0]=={p[1]!r} and {path}[1]=={p[2]}")
                        if p[3]: pat(p[3][0], path + "[2]")
                        else: conds.append(f"type({path}[2]) is tuple and {path}[2]==()")
                for i, p in enumerate(rule["patterns"]): pat(p, f"p{i}")
                out.append(f" if {' and '.join(conds) or 'True'}:"); r = ex(rule["body"], sc, 2); out.append(f"  return {r},w,c,e")
            out.append(" raise Unmatched()")
        text.append(head + "\n" + "\n".join(out))
    exec(compile("\n".join(text), "program", "exec"), env)
    for k in memo:
        if "f_" + k in env: env["f_" + k] = memoise(env["f_" + k])
    entry = env["f_" + program["entry"]]
    def run(x):
        v, w, c, e = entry(x); return v, w + 1, c, e + 1          # top.entry 1/0
    return run

def memoise(f):
    table = {}
    def g(*a):
        key = tuple(map(typed, a)) if any(type(x) is not int for x in a) else a
        r = table.get(key)
        if r is None:
            if len(table) > 300_000: table.clear()
            r = table[key] = f(*a)
        return r
    return g
def typed(x): return ("K", *x) if type(x) is Case else x

# ---- certificates -> values ------------------------------------------------------------------------------------
def z(x): return Case(("zrow", 0, x)) if x >= 0 else Case(("zrow", 1, -x - 1))
def mat(A): return tuple(tuple(z(x) for x in r) for r in A)
def snf_input(c): return (c["m"], c["n"], *(mat(c[k]) for k in ("A", "D", "U", "Ui", "V", "Vi", "B")), tuple(map(z, c["q"])))
def ob_input(c): return (c["m"], c["n"], mat(c["A"]), tuple(map(z, c["b"])), tuple(map(z, c["y"])), z(c["g"]), tuple(map(z, c["q"])), z(c["t"]), z(c["r"]))

# ---- start documents -------------------------------------------------------------------------------------------
def start(doc, x, W=None, C=None, selection=None):
    pool = dict(doc["pool"]); seen = {}
    def back(l):
        v = pool[l]
        return v if type(v) is int else ("t", *v[1]) if v[0] == "tuple" else ("c", *v[1:])
    for l in pool: seen[back(l)] = l
    counts = {k: n for k, n in doc["declarations"]} | {"option": 2, "order": 3, "truth": 2}
    def put(v):
        if type(v) is int: key = node = v
        elif type(v) is Case:
            p = put(v[2]); key = ("c", v[0], counts[v[0]], v[1], p); node = ["case", v[0], counts[v[0]], v[1], p]
        else:
            l = [put(u) for u in v]; key = ("t", *l); node = ["tuple", l]
        if key not in seen: seen[key] = f"i{len(pool)}"; pool[seen[key]] = node
        return seen[key]
    root = put(x); grant = {k: v for k, v in (("W", W), ("C", C)) if v is not None}
    return json.dumps({"batch": "R0354", "start": "s", "context": {"admission": "a", "admission_map": "am", "build": "b",
        "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "p",
        "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool, "admissions": {"x": root}, "offered": ["x"],
        "grant": grant, "declarations": doc["declarations"], "selection": selection or ["main", "entry", 1], "builtin_pool": doc["builtin_pool"],
        "program": doc["program"]}, separators=(",", ":"), ensure_ascii=False)

def evaluator(program, line):
    """Reference evaluator, streamed: (outcome, paid work, paid construction, committed events)."""
    raw = line.encode()
    with tempfile.TemporaryFile() as f, tempfile.TemporaryFile() as err:
        f.write(raw); f.seek(0)
        p = subprocess.Popen([program, "R0354/s", "ordinary", "program-stdin", str(len(raw))], stdin=f, stdout=subprocess.PIPE, stderr=err)
        w = c = e = 0; last = b""
        for l in p.stdout:
            last = l
            if b'"event_debit":' in l:
                a = l.split(b'"event_debit":[', 1)[1].split(b"]", 1)[0].split(b",")
                if b'"terminal":{"commit"' in l: w += int(a[0]); c += int(a[1]); e += 1
        rc = p.wait(); err.seek(0)
        if rc: return ("tool error", err.read()[:200].decode()), 0, 0, 0
    d = json.loads(last)
    if d["kind"] == "pre-entry": return ("report", d["report"]["cause"]), 0, 0, 0
    pr = d["projection"]
    r = ("result", pr["result"]) if "result" in pr else ("failure",) if "failure" in pr else ("cut", pr["stop"].get("axis"))
    return r, w, c, e
