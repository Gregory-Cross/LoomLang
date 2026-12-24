"""A's question, two shorter programs. usage: matching.py EVALUATOR A_PROGRAM
short: A's own input, edition 3, choices in place of and/or/xor on 0 and 1, without the tests that follow from the others.
rows:  edition 4, the neighbours of a left place one number."""
import itertools, json, random, sys, collections
from loomkit import Case, program, start, run
YES, NO = ("lit", Case("truth", 1, ())), ("lit", Case("truth", 0, ()))
call = lambda *a: ("call", *a); T, F = ("truth", 1), ("truth", 0); g = lambda x, i: ("get", x, i)
both = lambda *t: t[0] if len(t) == 1 else ("of", t[0], "truth", {1: both(*t[1:])}, NO)
loop = lambda end, name, x, body: ("of", ("compare", "n", 0), "order", {1: end}, ("let", "i", ("sub", "n", 1), ("let", "e", g(x, "i"), body)))
SHORT = program({
 "main": (["p"], ("of", ("compare", ("len", "p"), 6), "order", {1: call("check", *(g("p", i) for i in range(6)))}, NO)),
 "check": (["l", "r", "g", "m", "ls", "rs"], both(call("eq", ("len", "m"), ("add", ("len", "ls"), ("len", "rs"))), call("edges", "g", ("len", "g"), "l", "r"),
            call("matching", "g", "m", ("len", "m")), call("covered", "g", ("len", "g"), "ls", "rs"))),
 "eq": (["a", "b"], ("of", ("compare", "a", "b"), "order", {1: YES}, NO)),
 "lt": (["a", "b"], ("of", ("compare", "a", "b"), "order", {0: YES}, NO)),
 "edges": (["g", "n", "l", "r"], loop(YES, "edges", "g", both(call("eq", ("len", "e"), 2), call("lt", g("e", 0), "l"), call("lt", g("e", 1), "r"), call("edges", "g", "i", "l", "r")))),
 "has": (["g", "n", "u", "v"], loop(NO, "has", "g", ("of", both(call("eq", g("e", 0), "u"), call("eq", g("e", 1), "v")), "truth", {1: YES}, call("has", "g", "i", "u", "v")))),
 "apart": (["m", "n", "u", "v"], loop(YES, "apart", "m", ("of", call("eq", g("e", 0), "u"), "truth", {0: ("of", call("eq", g("e", 1), "v"), "truth", {0: call("apart", "m", "i", "u", "v")}, NO)}, NO))),
 "matching": (["g", "m", "n"], loop(YES, "matching", "m", both(call("eq", ("len", "e"), 2), call("has", "g", ("len", "g"), g("e", 0), g("e", 1)), call("apart", "m", "i", g("e", 0), g("e", 1)), call("matching", "g", "m", "i")))),
 "in": (["x", "n", "a"], loop(NO, "in", "x", ("of", call("eq", "e", "a"), "truth", {1: YES}, call("in", "x", "i", "a")))),
 "covered": (["g", "n", "ls", "rs"], loop(YES, "covered", "g", ("of", ("of", call("in", "ls", ("len", "ls"), g("e", 0)), "truth", {1: YES}, call("in", "rs", ("len", "rs"), g("e", 1))), "truth", {1: call("covered", "g", "i", "ls", "rs")}, NO))),
}, {})
C = lambda j: ("places", j, "c"); row, rows_, b, more = g("cell", 0), g("cell", 1), g("c", 0), g("c", 1); ONE = ("rows", 1, "cell")
ROWS = program({
 # input ⟨right places, rows, right cover as a number, one entry for each left place⟩: 1 free, 2 matched, 3 matched and in the cover; the partner as a power of 2
 "main": (["p"], ("let", "all", ("sub", ("shl", 1, g("p", 0)), 1), both(call("inside", g("p", 2), "all"), call("walk", g("p", 1), g("p", 3), g("p", 2), 0, "all")))),
 "walk": [([("rows", 0), ("places", 0), "rc", "used", "all"], call("inside", "rc", "used")),
          ([ONE, ("places", 1, "c"), "rc", "used", "all"], both(call("inside", row, "rc"), call("walk", rows_, "c", "rc", "used", "all"))),
          ([ONE, ("places", 2, "c"), "rc", "used", "all"], both(call("single", b), call("inside", b, row), call("inside", row, "rc"), call("away", b, "used"), call("walk", rows_, more, "rc", ("or", "used", b), "all"))),
          ([ONE, ("places", 3, "c"), "rc", "used", "all"], both(call("single", b), call("inside", b, row), call("inside", row, "all"), call("away", b, "rc"), call("away", b, "used"), call("walk", rows_, more, "rc", ("or", "used", b), "all"))),
          (["a", "b", "c", "d", "e"], NO)],
 "inside": (["a", "b"], ("of", ("compare", ("or", "a", "b"), "b"), "order", {1: YES}, NO)),
 "away": (["a", "b"], ("of", ("compare", ("and", "a", "b"), 0), "order", {1: YES}, NO)),
 "single": (["a"], ("of", ("compare", "a", 0), "order", {2: call("away", "a", ("sub", "a", 1))}, NO)),
}, {"rows": 2, "places": 4})
def rows_input(L, R, es, ms, ls, rs):
    a = [0] * L
    for u, v in es: a[u] |= 1 << v
    x, y = Case("rows", 0, ()), Case("places", 0, ()); m = dict(ms)
    for u in reversed(range(L)):
        x = Case("rows", 1, (a[u], x)); y = Case("places", 1, y) if u not in m else Case("places", 3 if u in ls else 2, (1 << m[u], y))
    return (R, x, sum(1 << v for v in rs), y)
def good(L, R, es, ms, ls, rs):
    return all(u < L and v < R for u, v in es) and set(ms) <= set(es) and len({u for u, _ in ms}) == len(ms) == len({v for _, v in ms}) and all(u in ls or v in rs for u, v in es) and len(ms) == len(ls) + len(rs)
def largest(es): return next(k for k in range(len(es), -1, -1) if any(len({u for u, _ in s}) == k == len({v for _, v in s}) for s in itertools.combinations(es, k)))
if __name__ == "__main__":
    ev = sys.argv[1]; A = json.load(open(sys.argv[2])); f = lambda d: (len(d["program"]["definitions"]), sum(len(x["sites"]) for x in d["program"]["definitions"].values()))
    print("definitions and sites: A", f(A), "short", f(SHORT), "rows", f(ROWS))
    print("| complete graph | A, edition 4 | short, edition 3 | rows, edition 4 |\n|---|---|---|---|")
    for n in (2, 4, 7):
        v = (n, n, tuple((i, j) for i in range(n) for j in range(n)), tuple((i, i) for i in range(n)), tuple(range(n)), ()); cells = []
        for doc, x, p in ((A, v, "a4-pair"), (SHORT, v, "a3b-pair"), (ROWS, rows_input(*v), "a4-pair")):
            r = run(ev, start(doc, x, p)); cells.append(f"{r['answer']}: {r['work']:,}/{r['construction']:,}; {r['bytes']:,} B")
        print(f"| {n} x {n} |", " | ".join(cells), "|")
    R = random.Random(5); seen = collections.Counter(); bad = 0
    for k in range(150):
        L, Q = R.randrange(4), R.randrange(4); al = [(i, j) for i in range(L) for j in range(Q)]; es = [e for e in al if R.random() < .5]; big = largest(es)
        ms = R.sample(es, min(big, len(es))) if R.random() < .8 else R.sample(al, min(len(al), 2)); c = [("l", i) for i in range(L)] + [("r", j) for j in range(Q)]
        covers = [s for s in itertools.combinations(c, min(len(ms), len(c))) if all(("l", u) in s or ("r", v) in s for u, v in es)]
        s = R.choice(covers) if covers and R.random() < .8 else R.sample(c, min(len(ms), len(c)))
        v = (L, Q, tuple(es), tuple(ms), tuple(i for t, i in s if t == "l"), tuple(i for t, i in s if t == "r")); w = good(*v)
        if w: assert len(ms) == big
        seen[w] += 1; bad += run(ev, start(SHORT, v, "a3b-pair"))["answer"] != f"truth.{int(w)}(⟨⟩)"; bad += run(ev, start(A, v, "a4-pair"))["answer"] != int(w)
        # a matching that uses a left place twice can't be written for the rows
        if len(dict(ms)) == len(ms): bad += run(ev, start(ROWS, rows_input(*v), "a4-pair"))["answer"] != f"truth.{int(w)}(⟨⟩)"
    print("random graphs and certificates:", dict(seen), "wrong answers", bad)
