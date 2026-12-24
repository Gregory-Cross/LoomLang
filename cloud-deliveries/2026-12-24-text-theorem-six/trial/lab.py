"""lab.py: builds an image with the harness inside, and runs it. TREE=e3|e4. The way of building is that of base.py (Bench); the checks are trial.c's."""
import collections, copy, glob, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; S = HERE.parent; TREE = os.environ.get("TREE", "e3"); M2 = S / TREE / "compiler/m2"; WORK = HERE / "work"
sys.path[:0] = [str(M2 / "development"), str(M2 / "machine")]
import a1_bundle, a1_emit, c_forms, calls
SHIM = str(S / "e3/compiler/m2/editions/E3/tests/linux"); FOUR = TREE == "e4"
raw = lambda s: s if type(s) is bytes else (json.dumps(s, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
def bundle(doc, depth):
    if FOUR: return a1_bundle.bundle(raw(doc), "production", None, 0, depth=depth)[0]
    old = a1_emit.DEPTH
    for m in (a1_emit, a1_bundle, calls): m.DEPTH = depth
    try: return a1_bundle.bundle(raw(doc), "production", None, 0)[0]
    finally:
        for m in (a1_emit, a1_bundle, calls): m.DEPTH = old
def widths(t):
    n = int(re.search(r"loom_a1_visits\[(\d+)\]", t)[1]); w = [0] * n
    size = {k: int(v) for k, v in re.findall(r"bool definition_(\d+)\(run \*r,activation \*caller,size_t call,cell \*pass\) \{\ncell frame\[(\d+)\]", t)}
    for d, i in re.findall(r"definition_(\d+)\(r,(?:&f|caller),(\d+),pass\)", t): w[int(i)] = int(size[d])
    root = int(re.search(r"root\(run \*r\) \{\ncell frame\[(\d+)\]", t)[1])
    return '#include <stddef.h>\nextern const size_t trial_width[]; extern const size_t trial_root;\nconst size_t trial_width[]={%s};\nconst size_t trial_root=%d;\n' % (",".join(map(str, w)), root)
objs, images = {}, {}
def image(doc, depth=64, cc="gcc", opt="", text=None, edits=(), harness=True):
    """text: a function on program.c. edits: [(unit, old, new)], each found once"""
    u = bundle(doc, depth)
    for n, a, b in edits:
        t = u[n].decode(); assert t.count(a) == 1, (n, t.count(a), a); u[n] = t.replace(a, b).encode()
    p = u["program.c"].decode()
    if text: p = text(p)
    if harness:
        w = widths(p); head = p[:p.index('#include "a1.h"')]; p = p.replace('#include "a1.h"\n', '#include "a1.h"\n#include "trial.h"\n', 1)
        u["trial.c"] = (head + (HERE / "trial.c").read_text()).encode(); u["trial_table.c"] = w.encode(); u["trial.h"] = (HERE / "trial.h").read_bytes()
    u["program.c"] = p.encode(); heads = b"".join(u[h] for h in sorted(u) if h.endswith(".h") and h != "trial.h"); parts = []
    for n in sorted(u):
        if not n.endswith(".c"): continue
        flags = [cc, *c_forms.FLAGS, "-isystem", SHIM] + (opt.split() if opt and n == "program.c" else []) + (["-O2", "-w"] if n == "trial.c" else [])
        th = u["trial.h"] if harness and n in ("trial.c", "program.c") else b""
        key = hashlib.sha256(u[n] + heads + th + " ".join(flags).encode()).hexdigest()[:24]; o = WORK / "o" / (key + ".o")
        if not o.exists():
            o.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=WORK) as d:
                for h in u:
                    if h.endswith(".h"): Path(d, h).write_bytes(u[h])
                Path(d, n).write_bytes(u[n]); r = subprocess.run([*flags, "-c", n, "-o", "x.o"], cwd=d, capture_output=True, text=True)
                if r.returncode: raise SystemExit(n + r.stderr[-3000:])
                os.replace(Path(d, "x.o"), o)
        parts.append(str(o))
    key = hashlib.sha256(" ".join([cc, *parts]).encode()).hexdigest()[:24]; f = WORK / "i" / key
    if not f.exists():
        f.parent.mkdir(exist_ok=True); r = subprocess.run([cc, *parts, "-o", str(f)], capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stderr[-3000:])
    return f
class Result: pass
def run(f, doc, observer="ordinary"):
    r, w = os.pipe(); a, b = os.pipe(); wire = a1_emit.prepare(raw(doc), observer)[1]
    p = subprocess.run([str(f)], input=wire, capture_output=True, pass_fds=(w, b), env=dict(LOOM_M1_READY=str(w), LOOM_M2_LIVE=str(b), LOOM_M2_CHALLENGE="0" * 32, **{k: os.environ[k] for k in ("TRIAL_SMALL", "TRIAL_POISON") if k in os.environ}), timeout=60)
    for x in (r, w, a, b): os.close(x)
    z = Result(); z.exit, z.out = p.returncode, p.stdout; e = p.stderr.decode(errors="replace").splitlines()
    z.bad = [l for l in e if l.startswith("VIOLATION")]; t = [l for l in e if l.startswith("TRIAL ")]; z.trial = json.loads(t[0][6:]) if t else None
    z.err = [l for l in e if not l.startswith(("VIOLATION", "TRIAL "))]
    try: z.last = json.loads(z.out.splitlines()[-1])
    except Exception: z.last = {}
    q = z.last.get("projection") or {}; z.stop = q.get("stop") if type(q) is dict else None; z.cause = (z.stop or {}).get("cause") if type(z.stop) is dict else None
    return z
class Sum:
    """adds up the counts of many runs"""
    def __init__(self): self.t, self.b, self.exits, self.first, self.runs = collections.Counter(), collections.Counter(), collections.Counter(), [], 0
    def add(self, name, z):
        self.runs += 1; self.exits[z.exit] += 1
        if z.trial is None: self.exits["no harness line"] += 1
        else:
            for s, k, n, b in z.trial["t"]: self.t[s, k] += n; self.b[s, k] += b
        if z.bad and len(self.first) < 12: self.first.append([name, z.exit, z.err[:1], z.bad[:2]])
    def data(self): return dict(runs=self.runs, exits={str(k): v for k, v in self.exits.items()}, bad=sum(self.b.values()), counts=[[s, k, n, self.b[s, k]] for (s, k), n in sorted(self.t.items())], first=self.first)
# documents
def doc(definitions, pool, x, W=100000, C=100000, schedule=None):
    return dict(batch="T", start="t", selection=[next(iter(definitions)), "entry", 1], admissions=dict(h="input"), offered=["h"], builtin_pool=[], grant=dict(W=W, C=C), pool=dict(pool, input=x), declarations={},
        context=dict(admission="A", admission_map="M", build="B", program="P", export="b", scope="serial-root", schedule=schedule or "no-external-interruption", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair" if FOUR else "a3b-pair")),
        program=dict(entry=next(iter(definitions)), definitions=definitions))
def D(params, root, **sites): return dict(parameters=params.split(), root=root, sites=sites)
def L(x): return ["local", x]
def K(x): return ["literal", x]
P01 = dict(zero=0, one=1, three=3)
def small(f, v="n", p="n"): return dict(c=["prim", "compare", ["c1", "c2"]], c1=L(f + "." + p), c2=K("one"))
OWN = {
 # f in its own arguments: g(n) = 0 if n<1, else n - g(g(n-1)); and one that also jumps with a call of itself in its argument
 "nested": (dict(main=D("x", "r", r=["call", "g", ["a"]], a=L("main.x")),
     g=D("n", "k", k=["case_of", "c", "order", [[0, "z"]], "e"], z=K("zero"), e=["prim", "sub", ["e1", "o"]], e1=L("g.n"), o=["call", "g", ["i"]], i=["call", "g", ["m"]], m=["prim", "sub", ["m1", "m2"]], m1=L("g.n"), m2=K("one"), **small("g"))), P01, 5),
 "nested-jump": (dict(main=D("x", "r", r=["call", "h", ["a", "b"]], a=L("main.x"), b=K("zero")),
     h=D("n acc", "k", k=["case_of", "c", "order", [[0, "d"]], "e"], d=L("h.acc"), e=["call", "h", ["m", "i"]], m=["prim", "sub", ["m1", "m2"]], m1=L("h.n"), m2=K("one"),
         i=["call", "h", ["z", "s"]], z=K("zero"), s=["prim", "add", ["s1", "s2"]], s1=L("h.acc"), s2=L("h.n"), **small("h"))), P01, 4),
 # p and q call each other, q also jumps while n>3
 "mutual": (dict(main=D("x", "r", r=["tuple", ["t1", "t2"]], t1=["call", "p", ["a", "b"]], a=L("main.x"), b=K("zero"), t2=["call", "q", ["a2", "b2"]], a2=L("main.x"), b2=K("one")),
     p=D("n a", "k", k=["case_of", "c", "order", [[0, "d"]], "e"], d=L("p.a"), e=["prim", "add", ["e1", "w"]], e1=K("one"), w=["call", "q", ["m", "v"]], m=["prim", "sub", ["m1", "m2"]], m1=L("p.n"), m2=K("one"), v=L("p.a"), **small("p")),
     q=D("n a", "k", k=["case_of", "c", "order", [[0, "d"]], "f"], d=L("q.a"), f=["case_of", "g", "order", [[2, "j"]], "e"], g=["prim", "compare", ["g1", "g2"]], g1=L("q.n"), g2=K("three"),
         j=["call", "q", ["jm", "jv"]], jm=["prim", "sub", ["j1", "j2"]], j1=L("q.n"), j2=K("one"), jv=["prim", "add", ["j3", "j4"]], j3=L("q.a"), j4=L("q.n"),
         e=["call", "p", ["m", "v"]], m=["prim", "sub", ["m1", "m2"]], m1=L("q.n"), m2=K("one"), v=L("q.a"), **small("q"))), P01, 7),
 # three parameters rotated by a jump: r(a,b,c) = [b,c] if a<1, else r(b,c,a-1)
 "rotate": (dict(main=D("x", "r", r=["call", "t", ["a", "b", "c"]], a=L("main.x"), b=K("three"), c=K("one")),
     t=D("a b c", "k", k=["case_of", "o", "order", [[0, "d"]], "e"], o=["prim", "compare", ["o1", "o2"]], o1=L("t.a"), o2=K("one"), d=["tuple", ["d1", "d2"]], d1=L("t.b"), d2=L("t.c"),
         e=["call", "t", ["x", "y", "z"]], x=L("t.b"), y=L("t.c"), z=["prim", "sub", ["z1", "z2"]], z1=L("t.a"), z2=K("one"))), P01, 4)}
def own(name, x=None, **k): d, p, i = OWN[name]; return doc(copy.deepcopy(d), p, i if x is None else x, **k)
def text_docs():
    for n in ("sum", "walk", "loop", "entry", "turns"): yield n, json.loads((S / "e3/reference/lean/E3-text/texts" / (n + ".json")).read_text())
def set_docs(kind):
    for f in sorted(glob.glob(str(S / "e3/compiler/m2/editions/E3/tests/documents/*.json"))):
        b = Path(f).read_bytes()
        if b'"call"' not in b: continue
        try: t = bundle(b, 64)["program.c"].decode()
        except Exception: continue
        if "bool definition_" not in t: continue
        if ("a1_match(r,&f" in t) == (kind == "rules"): yield Path(f).stem, json.loads(b)
def four(d):
    d = copy.deepcopy(d); d["context"]["descriptors"]["profile"] = "a4-pair" if FOUR else d["context"]["descriptors"]["profile"]; return d
def grant(d, W=None, C=None):
    d = copy.deepcopy(d)
    if W is not None: d["grant"]["W"] = W
    if C is not None: d["grant"]["C"] = C
    return d
def plan(d, at, after, cause="planned"): d = copy.deepcopy(d); d["context"]["schedule"] = dict(selection=list(at), after=after, cause=cause); return d
def call_sites(d): return [(f, s) for f, x in d["program"]["definitions"].items() for s, e in x["sites"].items() if type(e) is list and e and e[0] == "call"]
def inputs(name, d):
    p = d["pool"][next(iter(d["admissions"].values()))]
    if type(p) is int:
        for v in sorted({0, 1, 2, 3, p, 8}): 
            e = copy.deepcopy(d); h, l = next(iter(e["admissions"].items())); del e["pool"][l]
            twin = [k for k, x in e["pool"].items() if x == v and type(x) is int] # an equal value has one label
            if twin: e["admissions"][h] = twin[0]
            else: e["pool"][l] = v
            yield v, e
    elif name == "walk":
        for v in ([], [5], [1, 2, 3], [4, 0, 2, 7, 1]):
            e = copy.deepcopy(d); e["pool"].update({"f%d" % i: x for i, x in enumerate(v)}); e["pool"]["input"] = ["tuple", ["f%d" % i for i in range(len(v))]]; yield len(v), e
    else: yield "own", d
