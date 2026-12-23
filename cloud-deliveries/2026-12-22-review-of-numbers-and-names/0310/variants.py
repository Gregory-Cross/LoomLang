"""Import only. Program variants for d(i)-(iii) and the quotient certificate, under a new entry vmain(vcmd.k(fields)).
*_m: a clone in which every product nmul(x,y) is replaced by q_nmin(x,y) (same value; the ladder climbs the smaller factor).
q_cq*(a,b,c,g,qs): same operand checks as q_add; qs = quotients of Euclid on (|N|,D), LAST first, as option.1(<q,rest>) ending in option.0(<>).
 The fold (x,y) -> (q*x+y, x) from (1,0) keeps gcd(x,y)=1 for any naturals q, so reaching (|N|,D) proves lowest terms; then raw = g*c.
 A malformed list or quotient turns into none by the wrong-kind rows and fails the final equality, so it needs no separate check."""
import copy
from e3model import Case
import checkers
from checkers import B
def calls(d): return {s[1] for s in d["sites"].values() if s[0] == "call"}
def clone(defs):
    reach = {"nmul"}
    while True:
        more = {n for n, d in defs.items() if calls(d) & reach} - reach
        if not more: break
        reach |= more
    reach -= {"nmul", "q_nmin", "main", "rmain"}
    for n in sorted(reach):
        d = copy.deepcopy(defs[n])
        ren = lambda b: n + "_m" + b[len(n):] if b.startswith(n + ".") else b
        for k, s in d["sites"].items():
            if s[0] == "local": s[1] = ren(s[1])
            if s[0] == "call": s[1] = "q_nmin" if s[1] == "nmul" else s[1] + "_m" if s[1] in reach else s[1]
        defs[n + "_m"] = d
def cond(b, x, y, arms):
    k = "s%d" % b.n; b.n += 1; b.sites[k] = None
    c = b.prim("compare", x, y); b.sites[k] = ["case_of", c, "order", [[i, f()] for i, f in enumerate(arms)], None]; return k
def fold():
    b = B("q_fold"); root = "s0"; b.n = 1; it = lambda i: b.get(b.loc("q_fold.s0.b1"), i)
    end = b.new(["tuple", [b.L("x"), b.L("y")]])
    step = cond(b, it(0), b.lit("one"), [lambda: b.L("y"), lambda: b.prim("add", b.L("x"), b.L("y")),
                lambda: b.prim("add", b.call("q_nmin", b.L("x"), it(0)), b.L("y"))])
    rec = b.call("q_fold", it(1), step, b.L("x"))
    b.sites[root] = ["case_of", b.L("l"), "option", [[0, end], [1, rec]], None]
    return {"parameters": ["l", "x", "y"], "root": root, "sites": b.sites}
def cq(name, raw):
    b = B(name); a, bb, c, g, qs = (lambda x=x: b.L(x) for x in ("a", "b", "c", "g", "qs"))
    eq = lambda x, y, then: b.test(b.call("q_nat_eq", x, y), "one", then)
    signs = lambda r: b.call("q_nat_eq", b.call("sign", b.get(b.loc(r), 0)), b.call("sign", b.get(c(), 0)))
    same = lambda r: eq(b.get(b.loc(r), 1), b.get(c(), 1), lambda: eq(b.call("size", b.get(b.loc(r), 0)), b.call("size", b.get(c(), 0)), lambda: signs(r)))
    scaled = lambda r: checkers.scale_checks(b, r, c, g, None)
    rel = lambda: b.let(b.call(raw, a(), bb()), lambda r: cond(b, g(), b.lit("one"), [lambda: b.lit("zero"), lambda: same(r), lambda: scaled(r)]))
    core = lambda: b.let(b.call("q_fold", qs(), b.lit("one"), b.lit("zero")), lambda p:
        eq(b.get(b.loc(p), 0), b.call("size", b.get(c(), 0)), lambda: eq(b.get(b.loc(p), 1), b.get(c(), 1), rel)))
    root = b.test(b.call("q_status", a()), "zero", lambda: b.test(b.call("q_status", bb()), "zero", lambda:
           b.test(b.call("q_rawstatus", c()), "zero", lambda: b.test(b.call("q_isnat", g()), "one", core))))
    return {"parameters": ["a", "b", "c", "g", "qs"], "root": root, "sites": b.sites}
T = [("q_add", 2), ("q_mul", 2), ("q_add_m", 2), ("q_mul_m", 2), ("q_checkadd", 5), ("q_checkmul", 5), ("q_checkadd_m", 5), ("q_checkmul_m", 5),
     ("q_cg", 6), ("q_cgm", 6), ("q_cg_m", 6), ("q_cgm_m", 6), ("q_cq", 5), ("q_cqm", 5), ("q_cq_m", 5), ("q_cqm_m", 5)]
INDEX = {n: i for i, (n, a) in enumerate(T)}
def build(t):
    p, _ = checkers.build(t); d = p["definitions"]; del d["rmain"]
    d["q_fold"] = fold(); d["q_cq"] = cq("q_cq", "q_rawadd"); d["q_cqm"] = cq("q_cqm", "q_rawmul"); clone(d)
    b = B("vmain"); b.n = 1
    arms = [[k, b.call(f, *[b.get(b.loc("vmain.s0.b%d" % k), i) for i in range(ar)])] for k, (f, ar) in enumerate(T)]
    b.sites["s0"] = ["case_of", b.loc("vmain.cmd"), "vcmd", arms, None]
    d["vmain"] = {"parameters": ["cmd"], "root": "s0", "sites": b.sites}; p["entry"] = "vmain"
    return p, t["declarations"] + [["vcmd", len(T)]]
def quotients(n, d):
    l = Case("option", 0, ()); q = []; x, y = abs(n), d
    while y: q.append(x // y); x, y = y, x % y
    for v in q: l = Case("option", 1, (v, l))
    return l   # outermost = last quotient
