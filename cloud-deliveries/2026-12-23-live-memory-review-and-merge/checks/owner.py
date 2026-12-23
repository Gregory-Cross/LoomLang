"""owner.py IMAGE_SCOPE IMAGE_LAST : every program behind a number of OWNER.md, written again, on own.py under both rules and on
both images. N is found as largest_alive and tested: it returns at N and is refused at N-1. Last: what one added read can do under SCOPE."""
import sys, json
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "own")]
import draw, own
from compare import seen
x = lambda n: ("x", n); lit = lambda n: ("lit", n); let = lambda v, i, b: ("let", v, i, b)
add = lambda a, b: ("prim", "add", a, b); sub = lambda a, b: ("prim", "sub", a, b); call = lambda d, *a: ("call", d, list(a)); tup = lambda *a: ("tuple", list(a))
def zero(v, yes, no): return ("case_of", ("prim", "compare", v, lit("zero")), "order", [(1, "_", yes)], no)
def prog(inp, defs):
    s = draw.D(0); s.defs = {}
    s.pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "zero": 0, "one": 1, "two": 2, "x": inp}
    for d, (ps, body) in defs.items(): s.define(d, ps, body)
    return s.pool, [], "x", {"entry": "main", "definitions": s.defs}
def N(p, rule, image):
    big = {"W": 10**7, "C": 10**7, "L": 10**9}; o = own.run(draw.document(p, big), rule); n = o["largest"]; w = sum(e["price"][0] for e in o["events"])
    assert o["end"][0] == "returned" and seen(image, draw.document(p, big))["largest"] == n
    assert seen(image, draw.document(p, {**big, "L": n}))["end"][0] == "returned" and seen(image, draw.document(p, {**big, "L": n - 1}))["events"][-1]["stop"][0] == "live"
    return n, w
X, z, one = 2**63, lit("zero"), lit("one"); main = lambda b: {"main": (["x"], b)}
even = lambda o, end: (["n"], zero(x("n"), end, call(o, sub(x("n"), one))))
rare = lambda q: {**main(call("f", x("x"))), "f": (["n"], zero(x("n"), z, ("case_of", ("prim", "compare", x("n"), lit("x")), "order", [(2, "_", ("length", q))], add(one, call("f", sub(x("n"), one))))))}
T = [("four sums, each named", X, main(let("a", add(x("x"), z), let("b", add(x("a"), z), let("c", add(x("b"), z), let("d", add(x("c"), z), x("d")))))), 263, 135),
 ("four sums, no names", X, main(add(add(add(add(x("x"), z), z), z), z)), 132, 132),
 ("recursion with lists of 20, depth 100", 100, {**main(call("f", x("x"))), "f": (["n"], zero(x("n"), z, let("t", tup(*[x("n")] * 20), add(("length", x("t")), call("f", sub(x("n"), one))))))}, 5401, 2728),
 ("two sums, the first never read", X, main(let("a", add(x("x"), z), add(x("x"), one))), 133, 69),
 ("the same with one more read", X, main(let("a", add(x("x"), z), let("b", add(x("x"), one), x("a")))), 133, 133),
 ("loop that adds 1 to 1000", 1000, {**main(call("f", x("x"), z)), "f": (["n", "s"], zero(x("n"), x("s"), call("f", sub(x("n"), one), add(x("s"), x("n")))))}, 68, 68),
 ("recursion 100, no rare branch", 100, rare(tup()), 1084, 511), ("with a branch of 50 places", 100, rare(tup(*[one] * 50)), 5932, 5359),
 ("even and odd in turns", 100, {**main(call("even", x("x"))), "even": even("odd", one), "odd": even("even", z)}, 983, 410),
 ("one definition with a flag", 100, {**main(call("f", x("x"), one)), "f": (["n", "b"], zero(x("n"), x("b"), call("f", sub(x("n"), one), sub(one, x("b")))))}, 26, 25),
 ("SCOPE: a name read once", X, main(let("t", let("a", add(x("x"), z), tup(("length", tup(x("a"))))), let("b", add(x("x"), one), x("t")))), None, None),
 ("SCOPE: the same, a read of it put into the answer of the inner part", X, main(let("t", let("a", add(x("x"), z), tup(("length", tup(x("a"))), x("a"))), let("b", add(x("x"), one), x("t")))), None, None)]
bad = 0
for name, inp, defs, s, l in T:
    p = prog(inp, defs); (a, w), (b, _) = N(p, "scope", sys.argv[1]), N(p, "last", sys.argv[2]); ok = s is None or (a, b) == (s, l); bad += not ok
    print("%-68s scope %5d last read %5d  W %6d  %s" % (name, a, b, w, "" if s is None else "as on the page" if ok else "PAGE SAYS %s %s" % (s, l)))
sys.exit(bad)
