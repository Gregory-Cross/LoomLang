"""Losses, helper edges, broken premises, grants. Old on BASE, new on the draft."""
from common0373 import *; import certs as c
def show(tag, a, b):
    s = "same" if (a["kind"], a["value"]) == (b["kind"], b["value"]) else "DIFFERENT"
    f = lambda q: "%s %s [%s,%s,%s]" % (q["kind"], str(q["value"])[:40], q["W"], q["C"], q["n"])
    print("%-44s old %s | new %s | %s" % (tag, f(a), f(b), s), flush=True)
def diag(ds, m, n):
    I = lambda k: [[int(i == j) for j in range(k)] for i in range(k)]
    D = [[ds[i] if i == j else 0 for j in range(n)] for i in range(m)]; Z = lambda M: tuple(tuple(map(c.z, t)) for t in M)
    q = [ds[i + 1] // ds[i] if ds[i] else 0 for i in range(min(m, n) - 1)]
    return (m, n, Z(D), Z(D), Z(I(m)), Z(I(m)), Z(I(n)), Z(I(n)), Z(D), tuple(map(c.z, q)))
print("== whole checkers on small or sparse input")
for n in (1, 2, 3, 4): show("snf identity %dx%d" % (n, n), *pair("snf", diag([1] * n, n, n)))
show("snf zero 3x3", *pair("snf", diag([0] * 3, 3, 3))); show("snf diag(1,2,4) 3x3", *pair("snf", diag([1, 2, 4], 3, 3))); show("snf diag(2,6,60000) 3x3", *pair("snf", diag([2, 6, 60000], 3, 3)))
show("poly x*(x+1)", *pair("poly", c.factor([0, 1], [1, 1]))); show("poly x^3*x^3", *pair("poly", c.factor([0, 0, 0, 1], [0, 0, 0, 1])))
show("ob 1x1: 2x=1", *pair("ob", (1, 1, ((c.z(2),),), (c.z(1),), (c.z(1),), c.z(2), (c.z(1),), c.z(0), c.z(1))))
show("pell d=2", *pair("pell", c.pell(2, 0))); show("prime 2", *pair("prime", c.prime(2))); show("prime 3", *pair("prime", c.prime(3)))
print("== helpers, natural arguments")
big = 2**300 + 12345
for f, op, args, truth in [(f, op, (a, b), a * b) for f, op in (("library", "nmul"), ("poly", "nmul"), ("prime", "mul"), ("pell", "mul")) for a, b in ((0, 0), (0, big), (big, 0), (1, 1), (1, big), (big, 1), (2, 3), (2**70 - 1, 2**64))] \
        + [("prime", "mmul", (a, b, n), a * b % n) for a, b, n in ((0, 0, 5), (1, 4, 5), (4, 4, 5), (0, 1, 2), (2**89 - 3, 2**88 + 1, 2**89 - 1))] \
        + [("library", "ladder", (n, s, w), "⟨%d,%d⟩" % (w * (n // s), n % s)) for n, s, w in ((0, 1, 1), (1, 2, 1), (7, 7, 1), (big, 3, 5), (3, big, 5), (big, big, 0))] \
        + [("poly", "q_rem", (n, d), n % d) for n, d in ((0, 1), (1, 2), (5, 1), (big, 2), (big, big - 1), (6, 7))]:
    a, b = pair(f, args, op); show("%s.%s%s%s" % (f, op, tuple(x if x < 10**6 else "big" for x in args), "" if a["value"] == b["value"] == truth or str(a["value"]) == str(b["value"]) == str(truth) else " NOT THE TRUE VALUE"), a, b)
print("== helpers, premise broken (wrong kind, zero divisor, unreduced residue); grant W=C=5000")
bad = {"empty": E, "none": Case("option", 0, E), "pair": (1, 2)}
G = dict(W=5000, C=5000)
for f, op in (("pell", "mul"), ("library", "nmul"), ("poly", "nmul"), ("prime", "mul")):
    for x, y in ((0, "empty"), (0, "none"), ("empty", 0), (1, "pair"), (3, "none"), ("none", 3), ("empty", "empty")):
        show("%s.%s(%s,%s)" % (f, op, x, y), *pair(f, (bad.get(x, x), bad.get(y, y)), op, **G))
for x, y, n in ((0, "empty", 5), ("empty", 0, 5), (1, "none", 5), ("none", 1, 5), (3, 4, "none"), (7, 1, 5), (7, 2, 5), (3, 4, 0), (3, 4, 1)):
    show("prime.mmul(%s,%s,%s)" % (x, y, n), *pair("prime", (bad.get(x, x), bad.get(y, y), bad.get(n, n)), "mmul", **G))
for f, op, args in (("library", "ladder", ("none", 3, 1)), ("library", "ladder", (7, "none", 1)), ("library", "ladder", (1, 3, "none")), ("library", "ladder", (7, 3, "none")), ("library", "ladder", (7, 0, 1)),
        ("library", "frac_rem", ("none", 3)), ("library", "frac_rem", (7, "none")), ("library", "frac_rem", (7, 0)), ("library", "frac_rem", (0, 0))):
    show("%s.%s%s" % (f, op, args), *pair(f, tuple(bad.get(q, q) for q in args), op, **G))
print("== grants: full price, one less work, one less construction, zero")
for tag, f, op, v in (("prime 7", "prime", None, c.prime(7)), ("snf identity 2", "snf", None, diag([1, 1], 2, 2)), ("mul 0*(2^20)", "library", "nmul", (0, 2**20)), ("div 5 by 10^30", "library", "div", (c.z(5), c.z(10**30))), ("mul 13*9", "library", "nmul", (13, 9))):
    o, n = [at(d, op) if op else d for d in (old(f), new(f))]
    a, b = run(BASE, start(o, v, "a3b-pair")), run(DRAFT, start(n, v, "a4-pair"))
    for lab, W, C in (("old price", a["W"], a["C"]), ("new price", b["W"], b["C"]), ("old W-1", a["W"] - 1, a["C"]), ("new W-1", b["W"] - 1, b["C"]), ("old C-1", a["W"], a["C"] - 1), ("new C-1", b["W"], b["C"] - 1), ("zero", 0, 0)):
        p, q = run(BASE, start(o, v, "a3b-pair", W, C)), run(DRAFT, start(n, v, "a4-pair", W, C))
        g = lambda r: "returns" if r["kind"] == "return" else "stop:%s at %s" % (json.loads(r["value"])["stop"]["axis"], r["at"])
        print("%-15s %-10s (%d,%d): old %s | new %s" % (tag, lab, W, C, g(p), g(q)), flush=True)
