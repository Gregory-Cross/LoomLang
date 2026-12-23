"""usage: advice.py REF   Same function by branches and by rules, own cases that try to break the advice. Every start: evaluator under both observers against model.predict, field by field."""
import json, os, sys, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../shared")
import ref, model
from starts import doc, defn, ruled, rule, L, K, V, A
class Run2(model.Run):
    """model.Run is frozen. One correction found by the random programs (EDITION.md, E3-b and E3-e): an add or sub refused for work asks for null construction unless only one width is possible."""
    def op(s, D, a, env, o, n, ev):
        got = []
        def e(x): got.append(ev(x)); return got[-1]
        try: return super().op(D, a, env, o, n, e)
        except model.End:
            r = [r for r in s.out if r[0] == "event"][-1]
            if n[0] == "prim" and n[1] != "compare" and len(got) == 2 and all(isinstance(v, int) for v in got) and r[2] == D + "." + o and r[5][0] > r[7][0]:
                A, B = map(model.bits, got); m = max(A, B)
                S = ({A + 1} if A == B >= 2 else {m, m + 1}) if n[1] == "add" else {1} if A < B else set(range(1, max(1, A - 1) + 1)) if A == B else set(range(1, A + 1)) if A == B + 1 else {A - 1, A}
                r[5] = [r[5][0], min(S) if len(S) == 1 else None]
            raise
model.FAULT = os.environ.get("FAULT")
REF = sys.argv[1]; J = lambda x: json.loads(json.dumps(x)); runs = [0, 0]
def intern(P, v, C):
    if isinstance(v, int): c = v
    elif v[0] == "t": c = ["tuple", [intern(P, q, C) for q in v[1:]]]
    else: c = ["case", v[1], C[v[1]], v[2], intern(P, v[3], C)]
    for k, q in P.items():
        if q == c: return k
    P["q%d" % len(P)] = c; return "q%d" % (len(P) - 1)
DECL = [["a", 3], ["b", 1], ["w", 40]]
def run(defs, v, W=10**6, C=10**6, name="X"):
    P = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], **{"n%d" % i: i for i in range(10)}}; lab = intern(P, v, dict(DECL, option=2, order=3, truth=2))
    d = doc(name, defs, lab, W, C, ["d", "entry", 1], P, DECL)
    for o in ("ordinary", "linked-exact"):
        e, out, err = ref.run(REF, d, o)
        if e: return dict(out="exit %d: %s" % (e, err.strip()[:150]), paid=None, sites=0)
        got, want = J(model.reduce(ref.records(out), o != "ordinary")), J(Run2(d).go())
        if o == "ordinary": want[-1][2] = None
        runs[0] += 1; runs[1] += got != want
    evs = [r for r in got if r[0] == "event"]
    return dict(out=got[-1][1], paid=evs[-1][9], sites=sum(len(q["sites"]) for q in defs.values()))
def show(title, br, ru, vs, **k):
    for n, v in vs:
        a, b = run(br, v, **k), run(ru, v, **k); s = lambda r: "%s %s" % (r["paid"], json.dumps(r["out"], ensure_ascii=False) if isinstance(r["out"], dict) else r["out"])
        print("%-34s %-16s branches %-46s rules %-46s sites %d/%d%s" % (title, n, s(a), s(b), a["sites"], b["sites"], "" if a["out"] == b["out"] else "  OUTCOMES DIFFER"))
c = lambda j, v=("t",): ("c", "a", j, v)
wrapd = lambda: defn("c", dict(c=["call", "f", ["x"]], x=L("d.p")), "p")
# 1 whole value used again below a constructor head
br = dict(d=wrapd(), f=defn("s", dict(s=["case_of", "x", "a", [[1, "t"]], "z"], x=L("f.q"), t=["tuple", ["v", "y"]], v=L("f.s.b0"), y=L("f.q"), z=K("n0")), "q"))
reb = dict(d=wrapd(), f=ruled(dict(t=["tuple", ["v", "y"]], v=L("f.r0.v"), y=["case", "a", 1, "u"], u=L("f.r0.v"), z=K("n0")), ["q"], rule("t", A(1, V("v"))), rule("z", V("x"))))
two = dict(d=defn("c", dict(c=["call", "f", ["x", "xx"]], x=L("d.p"), xx=L("d.p")), "p"), f=ruled(dict(t=["tuple", ["v", "y"]], v=L("f.r0.v"), y=L("f.r0.y"), z=K("n0")), ["q", "q1"], rule("t", A(1, V("v")), V("y")), rule("z", V("x"), V("y"))))
vals = [("a.1(3)", c(1, 3)), ("a.1(2^200)", c(1, 2**200)), ("a.0", c(0))]
show("1 value again, rebuilt", br, reb, vals); show("1 value again, passed twice", br, two, vals)
# 2 inline in the entry, n nested tests a.1(a.1(..v)) -> v, else 0
def deep(n, helper):
    pat = V("v")
    for _ in range(n): pat = A(1, pat)
    if helper: return dict(d=wrapd(), f=ruled(dict(v=L("f.r0.v"), z=K("n0")), ["q"], rule("v", pat), rule("z", V("x"))))
    s = {}
    for i in range(n): s["s%d" % i] = ["case_of", "x%d" % i, "a", [[1, "s%d" % (i + 1)]], "z%d" % i]; s["x%d" % i] = L("d.p" if i == 0 else "d.s%d.b0" % (i - 1)); s["z%d" % i] = K("n0")
    s["s%d" % n] = L("d.s%d.b0" % (n - 1)); return dict(d=defn("s0", s, "p"))
def nest(n, v=7):
    for _ in range(n): v = c(1, v)
    return v
for n in (1, 2, 3, 6): show("2 inline in the entry, depth %d" % n, deep(n, 0), deep(n, 1), [("fits", nest(n))])
for n in (27, 28, 29): show("3 deep head, depth %d" % n, deep(n, 0), deep(n, 1), [("fits", nest(n))])
# 4 many heads; last of 40 tags
br = dict(d=wrapd(), f=defn("s", dict(s=["case_of", "x", "w", [[i, "k%d" % i] for i in range(40)], None], x=L("f.q"), **{"k%d" % i: K("n%d" % (i % 10)) for i in range(40)}), "q"))
ru = dict(d=wrapd(), f=ruled(dict({"k%d" % i: K("n%d" % (i % 10)) for i in range(40)}, o=K("none")), ["q"], *[rule("k%d" % i, ["con", "w", i, [V("v")]]) for i in range(40)], rule("o", V("x"))))
show("4 forty heads, inside a call", br, ru, [("first", ("c", "w", 0, 1)), ("last", ("c", "w", 39, 1)), ("outside", 5)])
# 5 a wide tuple: field i decides, stop at the first a.0, else go on; k fields
def wide(k, rules):
    if rules:
        s = {"c": ["call", "f", ["g%d" % i for i in range(k)]]}
        for i in range(k): s.update({"g%d" % i: ["get", "p%d" % i, "i%d" % i], "p%d" % i: L("d.p"), "i%d" % i: K("n%d" % i)})
        return dict(d=defn("c", s, "p"), f=ruled(dict({"k%d" % i: K("n%d" % i) for i in range(k)}, z=K("n9")), ["q%d" % i for i in range(k)], *[rule("k%d" % i, *[A(0) if j == i else V("v%d" % j) for j in range(k)]) for i in range(k)], rule("z", *[V("v%d" % j) for j in range(k)])))
    s = {"s%d" % k: K("n9")}
    for i in range(k): s.update({"s%d" % i: ["case_of", "g%d" % i, "a", [[0, "k%d" % i]], "s%d" % (i + 1)], "g%d" % i: ["get", "p%d" % i, "i%d" % i], "p%d" % i: L("d.p"), "i%d" % i: K("n%d" % i), "k%d" % i: K("n%d" % i)})
    return dict(d=defn("s0", s, "p"))
for k in (2, 8): show("5 tuple of %d fields" % k, wide(k, 0), wide(k, 1), [("first decides", ("t", c(0), *[c(1)] * (k - 1))), ("none decides", ("t", *[c(1)] * k))])
# 6 two arguments crosswise with one default; arguments already in a call
two_args = lambda: defn("c", dict(c=["call", "f", ["g0", "g1"]], g0=["get", "p0", "i0"], g1=["get", "p1", "i1"], p0=L("d.p"), p1=L("d.p"), i0=K("n0"), i1=K("n1")), "p")
br = dict(d=two_args(), f=defn("s", dict(s=["case_of", "x", "a", [[0, "t0"], [1, "t1"]], "z"], x=L("f.q"), t0=["case_of", "y0", "a", [[1, "l1"]], "z0"], y0=L("f.r"), l1=K("n1"), z0=K("n9"), t1=["case_of", "y1", "a", [[0, "l2"]], "z1"], y1=L("f.r"), l2=K("n2"), z1=K("n9"), z=K("n9")), "q", "r"))
ru = dict(d=two_args(), f=ruled(dict(l1=K("n1"), l2=K("n2"), z=K("n9")), ["q", "r"], rule("l1", A(0, V("u")), A(1, V("v"))), rule("l2", A(1, V("u")), A(0, V("v"))), rule("z", V("x"), V("y"))))
show("6 crosswise, one default", br, ru, [("0,1", ("t", c(0), c(1))), ("0,0", ("t", c(0), c(0))), ("2,2", ("t", c(2), c(2))), ("5,a.1 (outside)", ("t", 5, c(1))), ("a.0,5 (outside)", ("t", c(0), 5))])
# 7 computed subject: advice says branches. (a) one tag; (b) tag three deep in the computed value
g = defn("i", dict(i=L("g.q")), "q")
def comp(n, rules):
    d = deep(n, rules)
    if rules: d["d"] = defn("c", dict(c=["call", "f", ["h"]], h=["call", "g", ["x"]], x=L("d.p")), "p")
    else: d["d"]["sites"].update(x0=["call", "g", ["x"]], x=L("d.p"))
    return dict(d, g=g)
for n in (1, 2, 3, 5): show("7 computed value, %d tags deep" % n, comp(n, 0), comp(n, 1), [("fits", nest(n))])
# 8 a dear argument that one branch needs
dear = {"m": ["prim", "add", ["m1", "m2"]], "m1": K("n9"), "m2": K("n9")}
br = dict(d=defn("s", dict(s=["case_of", "x", "a", [[0, "z"], [1, "m"]], "y"], x=L("d.p"), z=K("n0"), y=K("n1"), **dear), "p"))
ru = dict(d=defn("c", dict(c=["call", "f", ["x", "m"]], x=L("d.p"), **dear), "p"), f=ruled(dict(z=K("n0"), v=L("f.r1.m"), y=K("n1")), ["q", "r"], rule("z", A(0), V("m")), rule("v", A(1, V("u")), V("m")), rule("y", V("x"), V("m"))))
show("8 dear argument passed ahead", br, ru, [("not needed", c(0)), ("needed", c(1))])
# 9 the author's four-site catch-all against one literal none
def size(cheap):
    s = dict(s2=L("f.r0.v"), s3=["prim", "add", ["s4", "s5"]], s4=L("f.r1.v"), s5=K("n1")); s.update(dict(o=K("none")) if cheap else dict(o=["case_of", "fr", "a", [[0, "fd"]], "fe"], fr=L("f.r2.x"), fd=K("n0"), fe=K("n0")))
    return dict(d=wrapd(), f=ruled(s, ["q"], rule("s2", A(0, V("v"))), rule("s3", A(1, V("v"))), rule("o", V("x"))))
print("9: left the author's catch-all, right a literal none"); show("9 catch-all", size(0), size(1), [("a.1(3)", c(1, 3)), ("a.2 (another tag)", c(2)), ("7", 7), ("b.0", ("c", "b", 0, 1)), ("tuple", ("t", 1))])
# 10 no catch-all
ru = size(1); ru["f"]["rules"].pop(); ru["f"]["sites"].pop("o"); br = dict(d=wrapd(), f=defn("s", dict(s=["case_of", "x", "a", [[0, "v"], [1, "s3"]], "z"], x=L("f.q"), v=L("f.s.b0"), s3=["prim", "add", ["s4", "s5"]], s4=L("f.s.b1"), s5=K("n1"), z=K("n0")), "q"))
show("10 no catch-all", br, ru, [("a.0(4)", c(0, 4)), ("7", 7)])
br2 = dict(d=wrapd(), f=ruled(dict(z=K("n0"), o=K("n9")), ["q"], rule("z", A(0, V("v"))), rule("o", V("x")))); ru2 = dict(d=wrapd(), f=ruled(dict(z=K("n0"), o=K("n9")), ["q"], rule("z", A(0)), rule("o", V("x"))))
print("11: left head a.0(v), right head a.0"); show("11 head without subpattern", br2, ru2, [("a.0(⟨⟩)", c(0)), ("a.0(5)", c(0, 5))])
print("starts x observers", runs[0], "differences between own model and evaluator", runs[1])
# random programs by rules
rng = random.Random(5); n = bad = 0; kinds = {}
for i in range(1200):
    def value(k): r = rng.random(); return rng.choice([0, 1, 5, 300]) if k == 0 or r < .2 else ("t", *[value(k - 1) for _ in range(rng.randrange(3))]) if r < .3 else rng.choice([lambda: c(rng.randrange(3), value(k - 1)), lambda: ("c", "b", 0, value(k - 1)), lambda: c(rng.randrange(3))])()
    ar = rng.randint(1, 3); rules, sites = [], {}
    for j in range(rng.randint(1, 6)):
        vs = []
        def pat(k):
            if k == 0 or rng.random() < .35: vs.append("v%d" % len(vs)); return V(vs[-1])
            if rng.random() < .15: return ["con", "b", 0, [pat(k - 1)]]
            return ["con", "a", rng.randrange(3), [pat(k - 1)] if rng.random() < .7 else []]
        ps = [pat(3) for _ in range(ar)]; b = "b%d" % j; ch = []
        for q in range(rng.randint(1, 3)): t = "b%d_%d" % (j, q); sites[t] = L("f.r%d.%s" % (j, rng.choice(vs))) if vs and rng.random() < .8 else K("n%d" % rng.randrange(10)); ch.append(t)
        if len(ch) == 2 and rng.random() < .3: sites[b] = ["prim", rng.choice(["add", "sub", "compare"]), ch]
        elif len(ch) == ar and rng.random() < .5: sites[b] = ["call", "f", ch]
        elif len(ch) == 1: sites[b] = ["case", "a", rng.randrange(3), ch[0]]
        else: sites[b] = ["tuple", ch]
        rules.append(rule(b, *ps))
    s = {"c": ["call", "f", ["g%d" % i for i in range(ar)]]}
    for q in range(ar): s.update({"g%d" % q: ["get", "p%d" % q, "i%d" % q], "p%d" % q: L("d.p"), "i%d" % q: K("n%d" % q)})
    r = run(dict(d=defn("c", s, "p"), f=ruled(sites, ["q%d" % q for q in range(ar)], *rules)), ("t", *[value(4) for _ in range(ar)]), W=rng.choice([20, 40, 120, 400]), C=rng.choice([0, 3, 30, 200]))
    k = r["out"] if isinstance(r["out"], str) else next(iter(r["out"])); kinds[k] = kinds.get(k, 0) + 1
print("random programs by rules:", sum(kinds.values()), kinds, "| starts x observers", runs[0], "differences", runs[1])
