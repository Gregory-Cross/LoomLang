"""The documents of this review, written from the description of the families, not with the author's generator. Edition 3.
Each function gives a document; `take` says which branch the payload chooses. All names differ from the author's."""
import json
def raw(d): return json.dumps(d, separators=(",", ":")).encode()
def doc(name, defs, arms, take, pool=None, sel=("m", "entry", 1)):
    pool = {"u": 7, **(pool or {}), "in": ["case", "t", arms, take, "u"]}
    return dict(batch="REV", start="%s-%d" % (name, take), context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"),
        export="b", program=name, schedule="no-external-interruption", scope="serial-root"), pool=pool, admissions={"h": "in"}, offered=["h"], grant=dict(W=10**7, C=10**6),
        declarations=[["t", arms]], program=dict(entry="m", definitions=defs), selection=list(sel), builtin_pool=[])
def D(root, sites, *params): return dict(parameters=list(params), root=root, sites=sites)
def flat(k, take=0):
    """k branches, each its variable plus a literal"""
    s, pool = {"g": ["local", "m.q"], "z": ["case_of", "g", "t", [[i, "r%d" % i] for i in range(k)], None]}, {}
    for i in range(k): s["l%d" % i], s["w%d" % i], pool["k%d" % i], s["r%d" % i] = ["local", "m.z.b%d" % i], ["literal", "k%d" % i], 500 + 3 * i, ["prim", "add", ["l%d" % i, "w%d" % i]]
    return doc("wide%d" % k, {"m": D("z", s, "q")}, k, take, pool)
def calls(k, take=0, n=2):
    """k branches, each a call with n arguments (its variable, then literals) of one adding definition; with n = 0 it adds two literals"""
    s, pool = {"g": ["local", "m.q"], "z": ["case_of", "g", "t", [[i, "r%d" % i] for i in range(k)], None]}, {}
    for i in range(k):
        a = []
        if n: s["l%d" % i] = ["local", "m.z.b%d" % i]; a = ["l%d" % i]
        for j in range(1, n): s["w%d_%d" % (i, j)], pool["k%d_%d" % (i, j)] = ["literal", "k%d_%d" % (i, j)], 500 + 50 * i + j; a.append("w%d_%d" % (i, j))
        s["r%d" % i] = ["call", "plus", a]
    ps = ["p%d" % j for j in range(n)]
    f = {"o": ["prim", "add", ["o1", "o2"]], "o1": ["local", "plus.p0"], "o2": ["local", "plus.p%d" % (n - 1)]}
    if n == 0: f["o1"], f["o2"], pool["z1"], pool["z2"] = ["literal", "z1"], ["literal", "z2"], 11, 22
    return doc("call%dx%d" % (k, n), {"m": D("z", s, "q"), "plus": D("o", f, *ps)}, k, take, pool)
def subject(d, take=0):
    """d choices, each the subject of the next one out; both branches give back the parameter"""
    s = {"core": ["local", "m.q"]}; under = "core"
    for i in range(d):
        s["e%d" % i], s["f%d" % i] = ["local", "m.q"], ["local", "m.q"]; s["z%d" % i] = ["case_of", under, "t", [[0, "e%d" % i], [1, "f%d" % i]], None]; under = "z%d" % i
    return doc("subj%d" % d, {"m": D(under, s, "q")}, 2, take)
def unequal(m, take=0):
    """8 branches, the fifth a tuple of m literals, the others of one"""
    s, pool = {"g": ["local", "m.q"], "z": ["case_of", "g", "t", [[i, "r%d" % i] for i in range(8)], None]}, {}
    for i in range(8):
        c = []
        for j in range(m if i == 4 else 1): n = "%d_%d" % (i, j); s["w" + n], pool["k" + n] = ["literal", "k" + n], 9000 * i + j; c.append("w" + n)
        s["r%d" % i] = ["tuple", c]
    return doc("uneq%d" % m, {"m": D("z", s, "q")}, 8, take, pool)
def chain(d, take=0, pad=0, first=False):
    """a branch that starts a chain of d definitions, each calling the next; the definition number `pad` holds a tuple of that many literals beside its call.
    With `first` the call comes before the literals, so a run is deep before it is long."""
    s = {"g": ["local", "m.q"], "z": ["case_of", "g", "t", [[0, "r"], [1, "e"]], None], "r": ["call", "c0", ["l"]], "l": ["local", "m.z.b0"], "e": ["local", "m.z.b1"]}
    defs, pool = {"m": D("z", s, "q")}, {}
    for i in range(d):
        n = "c%d" % i
        t = {"y": ["local", n + ".q"]} if i == d - 1 else {"y": ["call", "c%d" % (i + 1), ["yy"]], "yy": ["local", n + ".q"]}
        root = "y"
        if pad:
            for j in range(pad): t["h%d" % j] = ["literal", "k%d" % j]; pool["k%d" % j] = 40 + j
            t["tu"] = ["tuple", [*["y"] * first, *["h%d" % j for j in range(pad)], *["y"] * (not first)]]; root = "tu"
        defs[n] = D(root, t, "q")
    return doc("chain%dp%d" % (d, pad), defs, 2, take, pool)
def deep(d, take=0, pad=0): return chain(d, take, pad, True)
def loop(n, take=0):
    """a definition with n parameters that calls itself at its end while a comparison says so: a jump. The other parameters are carried along"""
    s = {"g": ["local", "m.q"], "z": ["case_of", "g", "t", [[0, "r"], [1, "e"]], None], "r": ["call", "lp", ["l"] + ["o%d" % j for j in range(1, n)]], "l": ["local", "m.z.b0"], "e": ["local", "m.z.b1"]}
    pool = {"one": 1, "nil": 0, **{"k%d" % j: 60 + j for j in range(1, n)}}
    for j in range(1, n): s["o%d" % j] = ["literal", "k%d" % j]
    t = {"cz": ["case_of", "cmp", "order", [[2, "again"]], "stop"], "cmp": ["prim", "compare", ["x", "zero"]], "x": ["local", "lp.p0"], "zero": ["literal", "nil"], "stop": ["local", "lp.p0"],
         "again": ["call", "lp", ["less"] + ["b%d" % j for j in range(1, n)]], "less": ["prim", "sub", ["x2", "un"]], "x2": ["local", "lp.p0"], "un": ["literal", "one"]}
    for j in range(1, n): t["b%d" % j] = ["local", "lp.p%d" % j]
    return doc("loop%d" % n, {"m": D("z", s, "q"), "lp": D("cz", t, *["p%d" % j for j in range(n)])}, 2, take, pool)
