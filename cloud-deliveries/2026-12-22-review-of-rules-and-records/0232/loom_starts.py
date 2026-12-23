"""Builds real a3b-pair start documents for finite graph results and runs them on the reference evaluator.
usage: python3 -B loom_starts.py REPO EVALUATOR OUTDIR
Independent answers come from set-based enumeration (oracle) below, not from the result under review."""
import itertools, json, sys
from pathlib import Path
REPO, EXE, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
sys.path.insert(0, str(REPO / "cloud-deliveries/2026-12-22-review-of-rules-and-records/reference-build"))
from run_start import run

class Def:
    """expression -> sites. L n: literal label, V b: local, C f a..: call, T a..: tuple, P op a b: prim,
    K name j payload: case, A subject name arms else: analysis; arm bodies are functions of the bound local."""
    def __init__(s, name, params=None): s.n, s.p, s.s, s.k = name, params, {}, 0
    def put(s, e):
        o = "s%d" % s.k; s.k += 1
        t = e[0]
        if t == "L": r = ["literal", e[1]]
        elif t == "V": r = ["local", e[1]]
        elif t == "C": r = ["call", e[1], [s.put(x) for x in e[2:]]]
        elif t == "T": r = ["tuple", [s.put(x) for x in e[1:]]]
        elif t == "P": r = ["prim", e[1], [s.put(e[2]), s.put(e[3])]]
        elif t == "K": r = ["case", e[1], e[2], s.put(e[3])]
        elif t == "A":
            sub = s.put(e[1]); arms = [[j, s.put(b)] for j, b in e[3]]
            r = ["case_of", sub, e[2], arms, None if e[4] is None else s.put(e[4])]
        s.s[o] = r; return o
def L(x): return ("L", x)
def V(x): return ("V", x)
def plain(name, params, e):
    d = Def(name); r = d.put(e); return {"parameters": params, "root": r, "sites": d.s}
def ruled(name, params, rules):
    d = Def(name); rs = [{"patterns": p, "body": d.put(b)} for p, b in rules]
    return {"parameters": params, "rules": rs, "sites": d.s}

def unary(k):
    "pool chain u0 = z, u(i+1) = s(u i) in the declared choice un/2"
    p = {"u0": ["case", "un", 2, 0, "e"]}
    for i in range(k): p["u%d" % (i + 1)] = ["case", "un", 2, 1, "u%d" % i]
    return p
def doc(name, defs, inp, pool=None, W=10**6, C=10**5, prog="P", decl=(("un", 2),)):
    P = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "v0": 0, "v1": 1, "v2": 2, "v3": 3}
    P.update(pool or {})
    return {"admissions": {"h0": inp}, "batch": "E3", "builtin_pool": ["e", "none"],
            "context": {"admission": "A0", "admission_map": "M", "build": "B0",
                        "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
                        "export": "b", "program": prog, "schedule": "no-external-interruption", "scope": "serial-root"},
            "declarations": [list(x) for x in decl], "grant": {"C": C, "W": W}, "offered": ["h0"], "pool": P,
            "program": {"definitions": defs, "entry": "d"}, "selection": ["d", "entry", 1], "start": name}

EQ = lambda a, b, yes, no: ("A", ("P", "compare", a, b), "order", [[1, yes]], no)
ADD = lambda *a: a[0] if len(a) == 1 else ("P", "add", ADD(*a[:-1]), a[-1])

# C1: the three possible edges 01, 02, 12 are three parameters with values 0 or 1; all eight written out by three definitions
C1 = {"d": plain("d", ["p"], ADD(("C", "g1", L("v0")), ("C", "g1", L("v1")))),
      "g1": plain("g1", ["a"], ADD(("C", "g2", V("g1.a"), L("v0")), ("C", "g2", V("g1.a"), L("v1")))),
      "g2": plain("g2", ["a", "b"], ADD(("C", "one", V("g2.a"), V("g2.b"), L("v0")), ("C", "one", V("g2.a"), V("g2.b"), L("v1")))),
      "one": plain("one", ["a", "b", "c"], EQ(ADD(V("one.a"), V("one.b"), V("one.c")), L("v1"), L("v1"), L("v0")))}
# C2: count the subsets of a unary list of pairs, by recursion on the list, with `m` edges already taken, that end with exactly one
def cnt():
    return ruled("cnt", ["l", "m", "e"], [
        ([["con", "un", 0, []], ["var", "m"], ["var", "e"]], EQ(V("cnt.r0.m"), V("cnt.r0.e"), L("v1"), L("v0"))),
        ([["con", "un", 1, [["var", "x"]]], ["var", "m"], ["var", "e"]],
         ADD(("C", "cnt", V("cnt.r1.x"), V("cnt.r1.m"), V("cnt.r1.e")),
             ("C", "cnt", V("cnt.r1.x"), ("P", "add", V("cnt.r1.m"), L("v1")), V("cnt.r1.e"))))])
C2 = {"d": plain("d", ["p"], ("C", "cnt", V("d.p"), L("v0"), L("v1"))), "cnt": cnt()}
# T: rows of the table by the same recursion; pairs = 0, 1, 3 as literals
T = {"d": plain("d", ["p"], ("T", ("T", ("C", "cnt", L("u0"), L("v0"), L("v0"))),
        ("T", *[("C", "cnt", L("u1"), L("v0"), L("v%d" % e)) for e in (0, 1)]),
        ("T", *[("C", "cnt", L("u3"), L("v0"), L("v%d" % e)) for e in (0, 1, 2, 3)]))), "cnt": cnt()}
# M: for n = 1, 2, 3 the number of graphs with three edges. On at most three vertices "has a triangle" is "has three edges" (paper step)
M = {"d": plain("d", ["p"], ("T", *[("C", "cnt", L(u), L("v0"), L("v3")) for u in ("u0", "u1", "u3")])), "cnt": cnt()}
# U: (cases, failures) of  degree sum = 2 * edges  over all graphs with 1, 2, 3 vertices; degrees written from the incidences
def U(bad=False):
    pair = lambda x, y: ("C", "plus", x, y)
    t3 = lambda: ("T", L("v1"), EQ(ADD(ADD(V("t3.a"), V("t3.b")), ADD(V("t3.a"), V("t3.c")), V("t3.b") if bad else ADD(V("t3.b"), V("t3.c"))),
                 ADD(ADD(V("t3.a"), V("t3.b"), V("t3.c")), ADD(V("t3.a"), V("t3.b"), V("t3.c"))), L("v0"), L("v1")))
    d = {"plus": None,
     "t1": plain("t1", ["a"], ("T", L("v1"), EQ(L("v0"), ADD(L("v0"), L("v0")), L("v0"), L("v1")))),
     "t2": plain("t2", ["a"], ("T", L("v1"), EQ(ADD(V("t2.a"), V("t2.a")), ADD(V("t2.a"), V("t2.a")), L("v0"), L("v1")))),
     "t3": plain("t3", ["a", "b", "c"], t3()),
     "h1": plain("h1", ["a"], pair(("C", "h2", V("h1.a"), L("v0")), ("C", "h2", V("h1.a"), L("v1")))),
     "h2": plain("h2", ["a", "b"], pair(("C", "t3", V("h2.a"), V("h2.b"), L("v0")), ("C", "t3", V("h2.a"), V("h2.b"), L("v1")))),
     "d": plain("d", ["p"], pair(pair(("C", "t1", V("d.p")), pair(("C", "t2", L("v0")), ("C", "t2", L("v1")))),
                                 pair(("C", "h1", L("v0")), ("C", "h1", L("v1")))))}
    k = {}; n = [0]
    def g(b, i):  # get b i as raw sites
        a, c, r = "g%da" % n[0], "g%db" % n[0], "g%d" % n[0]; n[0] += 1
        k[a] = ["local", b]; k[c] = ["literal", "v%d" % i]; k[r] = ["get", a, c]; return r
    f = [g("plus.x", 0), g("plus.y", 0), g("plus.x", 1), g("plus.y", 1)]
    k["q0"] = ["prim", "add", f[:2]]; k["q1"] = ["prim", "add", f[2:]]; k["r"] = ["tuple", ["q0", "q1"]]
    d["plus"] = {"parameters": ["x", "y"], "root": "r", "sites": k}
    return d
# L: the enumeration is a LIST GIVEN AS INPUT (masks as edge triples); the program cannot see a gap or a repeat
def lst(items):
    p = {}
    for t in itertools.product((0, 1), repeat=3): p["g%d%d%d" % t] = ["tuple", ["v%d" % b for b in t]]
    p["l0"] = ["case", "un", 2, 0, "e"]
    for i, t in enumerate(reversed(items)):
        p["c%d" % i] = ["tuple", ["g%d%d%d" % t, "l%d" % i]]; p["l%d" % (i + 1)] = ["case", "un", 2, 1, "c%d" % i]
    return p, "l%d" % len(items)
def walk():
    d = {"d": plain("d", ["p"], ("C", "w", V("d.p")))}
    sites = {"z": ["literal", "v0"], "r": ["prim", "add", ["a", "b"]], "b": ["call", "w", ["b1"]],
             "b1": ["get", "b2", "b3"], "b2": ["local", "w.r1.x"], "b3": ["literal", "v1"],
             "a": ["call", "is1", ["s"]], "s": ["prim", "add", ["s2", "i2"]], "s2": ["prim", "add", ["i0", "i1"]]}
    for i in range(3):
        sites.update({"i%d" % i: ["get", "h%d" % i, "j%d" % i], "j%d" % i: ["literal", "v%d" % i],
                      "h%d" % i: ["get", "x%d" % i, "o%d" % i], "x%d" % i: ["local", "w.r1.x"], "o%d" % i: ["literal", "v0"]})
    d["is1"] = plain("is1", ["m"], EQ(V("is1.m"), L("v1"), L("v1"), L("v0")))
    d["w"] = {"parameters": ["l"], "sites": sites, "rules": [
        {"patterns": [["con", "un", 0, []]], "body": "z"}, {"patterns": [["con", "un", 1, [["var", "x"]]]], "body": "r"}]}
    return d
# --- independent oracle: graphs as sets of two-element sets
def graphs(n):
    E = [frozenset(x) for x in itertools.combinations(range(n), 2)]
    return [frozenset(c) for k in range(len(E) + 1) for c in itertools.combinations(E, k)]
one = sum(len(g) == 1 for g in graphs(3))
table = [[sum(len(g) == e for g in graphs(n)) for e in range(n * (n - 1) // 2 + 1)] for n in (1, 2, 3)]
allg = [(n, g) for n in (1, 2, 3) for g in graphs(n)]
fails = sum(sum(sum(v in e for e in g) for v in range(n)) != 2 * len(g) for n, g in allg)
badfails = sum(g_sum != 2 * len(g) for n, g in allg for g_sum in [sum(sum(v in e for e in g) for v in range(n)) - (1 if n == 3 and frozenset((1, 2)) in g else 0)])
text = lambda x: "(" + ", ".join(map(str, x)) + ("," if len(x) == 1 else "") + ")"
eight = list(itertools.product((0, 1), repeat=3))
def L_(name, items):
    p, top = lst(items); return doc(name, walk(), top, p)
def short():  # nine entries: the eight graphs and one malformed entry with only two of its three fields, (0, 1)
    p, top = lst(eight); p["bad"] = ["tuple", ["v0", "v1"]]; p["cx"] = ["tuple", ["bad", top]]; p["lx"] = ["case", "un", 2, 1, "cx"]
    return doc("L-malformed", walk(), "lx", p)
cases = [("C1", doc("C1", C1, "v0"), one), ("C2", doc("C2", C2, "u3", unary(3)), one), ("T", doc("T", T, "v0", unary(3)), table),
         ("M", doc("M", M, "v0", unary(3)), [sum(any(all(frozenset(x) in g for x in itertools.combinations(t, 2)) for t in itertools.combinations(range(n), 3)) for g in graphs(n)) for n in (1, 2, 3)]),
         ("U", doc("U", U(), "v0"), [len(allg), fails]), ("U-bad-degree", doc("U-bad-degree", U(True), "v0"), [len(allg), badfails]),
         ("L-all", L_("L-all", eight), one),
         ("L-gap", L_("L-gap", eight[:1] + eight[2:]), "2 returned: a gap is not seen"),
         ("L-repeat", L_("L-repeat", eight + [(0, 0, 1)]), "4 returned: a repeat is not seen"),
         ("L-gap-and-repeat", L_("L-gap-and-repeat", [t for t in eight if t != (0, 0, 1)] + [(0, 1, 0)]), "3 returned from a wrong list"),
         ("L-malformed", short(), "a return that is no count: none, passed on by add, compare and the analysis")]
OUT.mkdir(parents=True, exist_ok=True)
def last(d, obs="linked-exact"):
    c, rows, err, raw = run(EXE, d, obs); return c, rows, err, raw
for name, d, want in cases:
    c, rows, err, raw = last(d)
    if c or not rows: print(name, "exit", c, err[:600]); continue
    p = rows[-1]["projection"]
    if "result" not in p: print(name, p); continue
    paid = [x for x in rows if x["kind"] == "private-event"][-1]["committed_pair"]
    f = dict(d, grant={"C": paid[1], "W": paid[0]}); c2, r2, e2, raw2 = last(f)
    c3, r3, e3, raw3 = last(f, "ordinary")
    w = dict(d, grant={"C": paid[1], "W": paid[0] - 1}); c4, r4, e4, raw4 = last(w)
    k = dict(d, grant={"C": paid[1] - 1, "W": paid[0]}); c5, r5, e5, raw5 = last(k)
    (OUT / (name + ".json")).write_bytes(json.dumps(f, ensure_ascii=False, separators=(",", ":")).encode() + b"\n")
    print(name, "| result", json.dumps(p["result"]), "| want", want, "| [W,C]", paid, "| exact grant: exit", c2, c3,
          "result", json.dumps(r2[-1]["projection"].get("result")), json.dumps(r3[-1]["projection"].get("result")), "available", r2[-1]["projection"]["available"], "lines", len(r2),
          "| W-1:", json.dumps({z: r4[-1]["projection"][z] for z in r4[-1]["projection"] if z in ("stop", "result", "failure")}),
          "| C-1:", json.dumps({z: r5[-1]["projection"][z] for z in r5[-1]["projection"] if z in ("stop", "result", "failure")}))

# What the record says about the program that ran
def same_label(d): return dict(d, start="SAME")
print()
D = {n: d for n, d, _ in cases}
for obs in ("ordinary",):
    ends = {n: last(same_label(D[n]), obs)[1][-1] for n in ("C1", "C2", "L-all", "L-gap-and-repeat")}
    print("ordinary projection under one start label:", {n: json.dumps(x["projection"], sort_keys=True) for n, x in ends.items()})
    print("  all equal:", len({json.dumps(x["projection"], sort_keys=True) for x in ends.values()}) == 1)
a = D["C2"]; b = json.loads(json.dumps(a))
b["program"]["definitions"]["unused"] = {"parameters": ["p"], "root": "r", "sites": {"r": ["literal", "v3"]}}
b["pool"]["zz"] = 12345
print("whole stream equal for two different documents (one more unreached definition and one more pool entry):", last(a)[3] == last(b)[3], "documents differ:", a != b)
c = json.loads(json.dumps(a)); c["context"]["build"] = "any-build-name"; c["context"]["program"] = "any-program-name"
sc = last(c)[1][0]["start_context"]; print("labels are echoed as written by the caller: build =", sc["build"], ", program =", sc["program"])
import re, hashlib
raw = last(a)[3]; doc_b = json.dumps(a, ensure_ascii=False, separators=(",", ":")).encode()
print("64-digit hexadecimal strings in the stream:", len(re.findall(rb"[0-9a-f]{64}", raw)), "; words in the last record:", sorted(last(a)[1][-1]))
