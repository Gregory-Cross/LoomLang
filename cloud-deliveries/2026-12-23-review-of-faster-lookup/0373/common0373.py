"""Shared by the checks of this review. Old and new programs, start documents, one run -> (kind, value, W, C, events).
The branch holds the new programs whole but, of the old ones, only Pell's. The old helpers of the others are rebuilt here:
prime mul/mmul from the DOT-0382 branch, nmul/ladder from Pell's mul/ladder (parameters renamed), poly nmul and the remainder
from their site counts. rebuild_check.py tests each rebuilt helper against the author's archived old prices."""
import copy, json, os, sys, collections
S = os.environ["S"]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import ref
BASE, DRAFT = S + "/ref-base/ref", S + "/w-0373/build/ref"
D = S + "/b/0373/dot-deliveries/2026-12-23-DOT-0373-YOUR-PROGRAMS-WITH-REAL-MULTIPLICATION/"
P382 = S + "/b/0382/dot-deliveries/2026-12-23-DOT-0382-RULES-INSTEAD-OF-BRANCHES/prime-RULES.json"
load = lambda p: json.load(open(p))
def prog(o):
    if isinstance(o, dict):
        if "definitions" in o: return o
        for v in o.values():
            r = prog(v)
            if r: return r
def rename(d, old, new, ps):
    d = copy.deepcopy(d); m = dict(zip(d["parameters"], ps))
    for a in d["sites"].values():
        if a[0] == "local":
            h, t = a[1].split(".", 1); a[1] = new + "." + m.get(t, t)
        if a[0] == "call" and a[1] == old: a[1] = new
    d["parameters"] = list(ps); return d
class B:
    """Writes a definition from nested lists; a string is a local (parameter or let), '#x' a literal."""
    def __init__(s, name, ps): s.n, s.ps, s.sites = name, ps, {}
    def put(s, e):
        k = "s%d" % len(s.sites); s.sites[k] = None
        if isinstance(e, str): v = ["literal", e[1:]] if e[0] == "#" else ["local", s.n + "." + e]
        elif e[0] == "let":
            a = s.put(e[1]); v = ["let", a, s.put(e[2](k))]
        elif e[0] == "cmp":                     # order analysis with three arms
            c = s.put(["prim", "compare", e[1], e[2]]); v = ["case_of", c, "order", [[j, s.put(x)] for j, x in enumerate(e[3:])], None]
        elif e[0] in ("prim", "call"): v = [e[0], e[1], [s.put(x) for x in e[2:]]]
        elif e[0] == "get": v = ["get", s.put(e[1]), s.put(e[2])]
        elif e[0] == "tuple": v = ["tuple", [s.put(x) for x in e[1:]]]
        s.sites[k] = v; return k
    def done(s, e): r = s.put(e); return dict(parameters=s.ps, root=r, sites=s.sites)
def remainder(name):
    arm = ["let", ["call", name, "n", ["prim", "add", "d", "d"]], lambda r: ["cmp", "d", r, ["prim", "sub", r, "d"], ["prim", "sub", r, "d"], r]]
    return B(name, ["n", "d"]).done(["cmp", "d", "n", arm, arm, "n"])
def polymul():
    go = ["get", ["call", "ladder", "a", "#one", "b"], "#zero"]
    return B("nmul", ["a", "b"]).done(["cmp", "a", "#zero", ["cmp", "b", "#zero", go, "#zero", go], "#zero", ["cmp", "b", "#zero", go, "#zero", go]])
FAM = dict(pell="CHECKER-PELL", snf="CHECKER-SNF", ob="CHECKER-OB", poly="CHECKER-POLY", prime="CHECKER-PRIME", library="LIBRARY-R1")
def new(f): return load(D + FAM[f] + ".json")
def old(f):
    x = new(f); ds = x["program"]["definitions"]; pell = load(D + "OLD-START.json")["program"]["definitions"]
    if f == "pell": ds["mul"] = pell["mul"]; return x
    if f == "prime":
        q = prog(load(P382))["definitions"]; ds["mul"], ds["mmul"] = q["mul"], q["mmul"]; return x
    ds["ladder"] = rename(pell["ladder"], "ladder", "ladder", ["n", "step", "w"])
    ds["nmul"] = polymul() if f == "poly" else rename(pell["mul"], "mul", "nmul", ["a", "b"])
    for r in ("frac_rem", "q_rem"):
        if r in ds: ds[r] = remainder(r)
    return x
def at(doc, op):
    """A new unary entry t that calls op on the fields of its input (closure of what it reaches)."""
    x = copy.deepcopy(doc); ds = x["program"]["definitions"]; ps = ds[op]["parameters"]; nums = ["zero", "one", "two", "three", "four", "five", "six"]
    ds["t"] = B("t", ["x"]).done(["call", op] + [["get", "x", "#" + nums[i]] for i in range(len(ps))])
    todo, keep = ["t"], set()
    while todo:
        n = todo.pop()
        if n in keep: continue
        keep.add(n); todo += [a[1] for a in ds[n]["sites"].values() if a[0] == "call"]
    x["program"] = dict(entry="t", definitions={k: v for k, v in ds.items() if k in keep}); return x
class Case(collections.namedtuple("Case", "ch j v")): pass
E = ()
def z(n): return Case("zrow", int(n < 0), n if n >= 0 else -n - 1)
def linked(xs):
    r = ()
    for x in reversed(list(xs)): r = (x, r)
    return r
def start(doc, value, profile, W=10**9, C=10**9):
    pool = copy.deepcopy(doc["pool"]); counts = dict(doc["declarations"]); counts.update(option=2, truth=2, order=3); by = {}
    def val(k):
        a = pool[k]
        if isinstance(a, int): return a
        return tuple(val(q) for q in a[1]) if a[0] == "tuple" else Case(a[1], a[3], val(a[4]))
    key = lambda v: v if isinstance(v, int) else ("case", v.ch, v.j, key(v.v)) if isinstance(v, Case) else ("tuple",) + tuple(map(key, v))
    for k in pool: by[key(val(k))] = k
    def inst(v):
        q = key(v)
        if q not in by:
            row = v if isinstance(v, int) else ["case", v.ch, counts[v.ch], v.j, inst(v.v)] if isinstance(v, Case) else ["tuple", [inst(y) for y in v]]
            by[q] = "in%d" % len(pool); pool[by[q]] = row
        return by[q]
    r = inst(value); e = doc["program"]["entry"]
    return dict(batch="REV0373", start="s", context=dict(admission="a", admission_map="m", build="b", descriptors=dict(canonical="K0", hash="H0", profile=profile),
        export="b", program="p", schedule="no-external-interruption", scope="serial-root"), pool=pool, admissions=dict(input=r), offered=["input"],
        grant=dict(W=W, C=C), declarations=doc["declarations"], program=doc["program"], selection=[e, "entry", 1], builtin_pool=doc["builtin_pool"])
def run(exe, d, observer="ordinary", timeout=300):
    x, o, err = ref.run(exe, d, observer, timeout)
    if x: return dict(kind="tool-error", value=err.strip()[:200], W=None, C=None, n=None)
    w = c = n = 0; last = None; ops = collections.Counter()
    for l in o.splitlines():
        r = json.loads(l)
        if "event_debit" in r:
            w += r["event_debit"][0]; c += r["event_debit"][1]; n += r["settled"] != r["balances_before"]; ops[r["event"]] += 1; lastev = r
        last = r
    if last["kind"] != "public-projection": return dict(kind=last["kind"], value=json.dumps(last)[:300], W=w, C=c, n=n)
    assert [w, c] == lastev["committed_pair"], (w, c, lastev["committed_pair"])
    p = last["projection"]; k = "return" if "result" in p else "stop" 
    return dict(kind=k, value=p.get("result", json.dumps(p, sort_keys=True)[:300]), W=w, C=c, n=n, ops=dict(ops), at=lastev["site"])
def pair(f, value, op=None, **g):
    a, b = old(f), new(f)
    if op: a, b = at(a, op), at(b, op)
    return run(BASE, start(a, value, "a3b-pair", **g)), run(DRAFT, start(b, value, "a4-pair", **g))
