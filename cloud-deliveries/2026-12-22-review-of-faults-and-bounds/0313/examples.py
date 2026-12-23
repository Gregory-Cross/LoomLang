"""The author's ledger on the reviewer's interpreter, and the six main documents: own algebra, evaluator at exact and at short grants.  examples.py DELIVERY REF"""
import sys, os, glob, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e3 import *
D, REF = sys.argv[1:3]; prog = json.load(open(D + "/PROGRAM.json")); M = Machine(prog)
def P(s):
    """'x4y2 -3x2y2 1' -> polynomial"""
    import re
    p = {}
    for t in s.split():
        c, m = re.fullmatch(r"(-?[\d/]*)((?:[xyz]\d*)*)", t).groups(); e = dict((v, int(n or 1)) for v, n in re.findall(r"([xyz])(\d*)", m))
        p = padd(p, {tuple(e.get(v, 0) for v in "xyz"): Fr(c + "1" if c in ("", "-") else c)})
    return p
MO = P("x4y2 x2y4 -3x2y2 1")
CLAIM = {"lagrange": (P("x2 -2xy y2 2z2"), [(1, P("x -y")), (2, P("z"))]), "amgm4": (P("x4 -2x2y2 y4"), [(1, P("x2 -y2"))]),
 "motzkin-multiple": (pmul(P("1 x2"), MO), [(1, P("1 -x2y2")), (1, P("xy -x3y")), (1, P("x -xy2"))]), "weighted-rational": (P("1/2x2 -1/3xy 1/18y2"), [(Fr(1, 2), P("x -1/3y"))]),
 "linear-inconsistent": [(P("x"), P("1")), (P("1 -x"), P("1"))], "quadratic-inconsistent": [(P("x2 -1"), P("-1")), (P("x"), P("x"))]}
def value(doc):
    memo = {}
    def g(l):
        x = doc["pool"][l]
        if l not in memo: memo[l] = x if isnat(x) else tuple(map(g, x[1])) if x[0] == "tuple" else Case(x[1], x[3], g(x[4]))
        return memo[l]
    return g(doc["admissions"]["input"])
def un(x): return x if isnat(x) else tuple(map(un, x[1:])) if x[0] == "tuple" else Case(x[1], x[2], un(x[3]))
def go():
    assert sum((pmul(a, a).get((2, 2, 0), 0) for a in [P("xy")])) == 1
    Hm = P("x4y2 x2y4 -3x2y2z2 z6"); s = {}
    for g in (P("z4 -x2y2"), P("xyz2 -x3y"), P("xz3 -xy2z")): s = padd(s, pmul(g, g))
    print("homogeneous (x2+z2)M = three squares:", s == pmul(P("x2 z2"), Hm))
    print("2(x2+y2+z2)-(x+y)2 is the Lagrange polynomial:", padd(P("2x2 2y2 2z2"), pmul(P("x y"), P("x y")), -1) == CLAIM["lagrange"][0])
    n = ok = 0; tot = [0, 0, 0]
    for f in sorted(glob.glob(D + "/PREDICTIONS-*")):
        for l in open(f):
            r = json.loads(l); v = un(r["payload"]); got = M.run(r["op"], v); n += 1; ok += (got if isnat(got) else show(got)) == r["shown"] and M.m == [r["W"], r["C"], r["E"]]
            if r["op"] in ("sos", "ns"): assert judge(r["op"], v)[0] == got
            tot = [a + b for a, b in zip(tot, M.m)]
    print("ledger rows equal in answer, W, C, E on the reviewer's interpreter: %d/%d; totals %s" % (ok, n, tot))
    rep = open(D + "/REPORT.md").read()
    for k, c in CLAIM.items():
        doc = json.load(open(D + "/EXAMPLE-%s.json" % k)); assert doc["program"] == prog["program"]; v = value(doc)
        same = (rpoly(v.v[0]), [(rfr(a), rpoly(b)) for a, b in items(v.v[1])]) == c if v.j == 6 else [(rpoly(a), rpoly(b)) for a, b in items(v.v)] == c
        M.run(OPS[v.j], v.v); W, C, E = M.m; out = []
        for g in ((W, C), (W - 1, C), (W, C - 1)):
            d = dict(doc, grant={"W": g[0], "C": g[1]}); rc, pj, pv = evaluator(REF, d); p = pj["projection"]; out.append("result %s" % p["result"] if "result" in p else "stop " + str(p["stop"].get("axis")))
            if g == (W, C): assert pv["committed_pair"] == [W, C] and pv["committed_prefix_after"] == E
        print(k, "| document holds the claimed identity:", same, "| identity true:", judge(OPS[v.j], v.v)[0] == 1, "|", W, C, E, "in REPORT:", "| %d | %d | %d |" % (W, C, E) in rep, "| exact, W-1, C-1:", out, flush=True)
    b = json.load(open(D + "/OUTPUT_BINDINGS.json")); print("bindings:", str(b)[:0], end="")
    def walk(x):
        if isinstance(x, dict):
            p = x.get("path") or x.get("file") or x.get("name"); s = x.get("sha256")
            if p and s: yield p, s
            for k, y in x.items():
                if isinstance(y, str) and len(y) == 64 and k != "sha256": yield k, y
                else: yield from walk(y)
        elif isinstance(x, list):
            for y in x: yield from walk(y)
    e = [(p, s, os.path.exists(D + "/" + p) and hashlib.sha256(open(D + "/" + p, "rb").read()).hexdigest() == s) for p, s in walk(b)]
    print(len(e), "entries, equal:", sum(x[2] for x in e), [x[0] for x in e if not x[2]][:5])
big(go)
