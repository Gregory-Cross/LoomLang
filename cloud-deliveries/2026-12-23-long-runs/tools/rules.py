"""rules.py [NAME...] : the ten rules of LOOPS.md, each as a pair of programs with one input and one answer, on both sides."""
import json, random, re, sys
import long_programs as Q, rig
from long_programs import define, start, raw, SAME, NEXT, L, P, SUM, EDGES
N = 1000
rng = random.Random(7)
T = tuple(rng.randrange(1, 1024) for _ in range(N))
GET = lambda t, i: ("get", t, i)
X0, X1 = GET(P("x"), L("zero")), GET(P("x"), L("one"))
CHECK = lambda walk: [define("main", ["x"], SAME(walk, X1, L("yes"), L("no")))]
UP = CHECK(("call", "walk", X0, ("length", X0), L("zero"), L("zero"))) + [define("walk", ["t", "n", "i", "s"], SAME(P("i"), P("n"), P("s"),
     ("call", "walk", P("t"), P("n"), NEXT("i"), ("add", P("s"), GET(P("t"), P("i"))))))]
FIRST = [define("main", ["x"], ("call", "walk", L("zero"), L("zero"), X0, ("length", X0), X1)),
         define("walk", ["i", "s", "t", "n", "w"], SAME(P("i"), P("n"), SAME(P("s"), P("w"), L("yes"), L("no")),
                ("call", "walk", NEXT("i"), ("add", P("s"), GET(P("t"), P("i"))), P("t"), P("n"), P("w"))))]
DOWN = CHECK(("call", "walk", X0, ("sub", ("length", X0), L("one")), L("zero"))) + [define("walk", ["t", "i", "s"],
       SAME(P("i"), L("zero"), ("add", P("s"), GET(P("t"), P("i"))),
            ("call", "walk", P("t"), ("sub", P("i"), L("one")), ("add", P("s"), GET(P("t"), P("i"))))))]
CHAIN = CHECK(("call", "walk", X0, L("zero"))) + [define("walk", ["l", "s"], ("of", P("l"), "option",
        {1: ("call", "walk", GET(P("c"), L("one")), ("add", P("s"), GET(P("c"), L("zero"))))}, P("s"), "c"))]
CHAIN_FIRST = CHECK(("call", "walk", L("zero"), X0)) + [define("walk", ["s", "l"], ("of", P("l"), "option",
        {1: ("call", "walk", ("add", P("s"), GET(P("c"), L("zero"))), GET(P("c"), L("one")))}, P("s"), "c"))]
TWO = CHECK(("call", "walk", X0, ("length", X0), L("zero"), L("zero"))) + [define("walk", ["t", "n", "i", "s"], SAME(P("i"), P("n"), P("s"),
      ("call", "walk", P("t"), P("n"), ("add", P("i"), L("two")),
       ("add", ("add", P("s"), GET(P("t"), P("i"))), GET(P("t"), NEXT("i"))))))]
TWICE = lambda body: CHECK(("call", "walk", X0, ("length", X0), L("zero"), L("zero"))) + [define("walk", ["t", "n", "i", "s"], SAME(P("i"), P("n"), P("s"),
      ("call", "walk", P("t"), P("n"), NEXT("i"), body)))]
AGAIN = TWICE(("add", ("add", P("s"), GET(P("t"), P("i"))), GET(P("t"), P("i"))))
LET = TWICE(("let", "v", GET(P("t"), P("i")), ("add", ("add", P("s"), P("v")), P("v"))))
# A sum with signs. The input is <sizes, signs, claimed size>; the sign of the sum is not asked for.
STEP = lambda name: ("call", name, GET(P("sum"), L("zero")), GET(P("sum"), L("one")), GET(P("t"), P("i")))
TUPLE = [define("main", ["x"], SAME(GET(("call", "walk", X0, X1, ("length", X0), L("zero"), ("tuple", L("yes"), L("zero"))), L("one")), GET(P("x"), L("two")), L("yes"), L("no"))),
         define("walk", ["t", "c", "n", "i", "sum"], SAME(P("i"), P("n"), P("sum"), ("call", "walk", P("t"), P("c"), P("n"), NEXT("i"),
                ("of", GET(P("c"), P("i")), "truth", {1: STEP("plus")}, STEP("minus"))))), *EDGES[3:]]
ROUND = lambda flag, size: ("call", "walk", P("t"), P("c"), P("n"), NEXT("i"), L(flag), size)
D = GET(P("t"), P("i"))
SPLIT = lambda same, other: ("of", ("compare", P("s"), P("d")), "order", {0: ROUND(other, ("sub", P("d"), P("s")))}, ROUND(same, ("sub", P("s"), P("d"))))
ARMS = [define("main", ["x"], SAME(("call", "walk", X0, X1, ("length", X0), L("zero"), L("yes"), L("zero")), GET(P("x"), L("two")), L("yes"), L("no"))),
        define("walk", ["t", "c", "n", "i", "f", "s"], SAME(P("i"), P("n"), P("s"), ("of", P("f"), "truth", {
               1: ("of", GET(P("c"), P("i")), "truth", {1: ROUND("yes", ("add", P("s"), D))}, ("let", "d", D, SPLIT("yes", "no")))},
               ("of", GET(P("c"), P("i")), "truth", {1: ("let", "d", D, SPLIT("no", "yes"))}, ROUND("no", ("add", P("s"), D))))))]
OUTER_FIRST = [define("main", ["x"], ("call", "outer", ("tuple", L("yes"), L("zero")), X0, X1, ("length", X1), L("zero"), GET(P("x"), L("two")))),
               define("outer", ["sum", "r", "c", "n", "i", "w"], SAME(P("i"), P("n"),
                      SAME(GET(P("sum"), L("one")), GET(P("w"), L("one")), ("of", GET(P("sum"), L("zero")), "truth", {1: GET(P("w"), L("zero"))},
                           ("of", GET(P("w"), L("zero")), "truth", {1: L("no")}, L("yes"))), L("no")),
                      ("call", "outer", ("call", "inner", GET(P("r"), P("i")), P("c"), P("n"), GET(P("c"), P("i")), NEXT("i"), P("sum")),
                       P("r"), P("c"), P("n"), NEXT("i"), P("w")))), *EDGES[2:]]


def renamed(d, words):
    """The same start with other names of definitions, parameters and sites."""
    t = json.dumps(d["program"])
    for a, b in words.items():
        t = re.sub(r'(?<=["\.])%s(?=["\.])' % a, b, t)
    return dict(d, program=json.loads(t), selection=["main", json.loads(t)["definitions"]["main"]["root"], 1])


def chain(t):
    v = ("case", "option", 2, 0, ())
    for x in reversed(t):
        v = ("case", "option", 2, 1, (x, v))
    return v


signs = tuple(("case", "truth", 2, rng.randrange(2), ()) for _ in T)
signed = abs(sum(t if s[3] else -t for t, s in zip(T, signs)))
wide = tuple(t << 190 | 1 for t in T)
S, U = (T, sum(T)), lambda title, prog, v, **k: start(title, prog, v, **k)
edge = Q.make("edges", 30)
names = {"walk": "walk-through-the-list", "t": "entries-of-the-list", "n": "number-of-entries", "i": "present-position", "s": "sum-until-now", **{"s%d" % i: "expression-%03d" % i for i in range(1, 40)}}
back = Q.random.Random("edges-30-1")
rows = [[0] * 30 for _ in range(30)]
for i in range(30):
    for j in range(i):
        rows[i][j] = rows[j][i] = back.randrange(1, 1024)
colours = tuple(back.randrange(2) for _ in range(30)); tot = Q.total_of(rows, colours)
edge_in = (tuple(map(tuple, rows)), colours, (("case", "truth", 2, int(tot >= 0), ()), abs(tot)))
PAIRS = {
    "1 nothing waits around a loop": (U("a", EDGES, edge_in), U("b", OUTER_FIRST, edge_in)),
    "2 computed arguments first": (U("a", SUM, S), U("b", FIRST, S)),
    "3 carry only what a turn needs": (U("a", SUM, S), U("b", UP, S)),
    "4 count down to zero": (U("a", UP, S), U("b", DOWN, S)),
    "5 a chain in place of an index": (U("a", UP, S), U("b", CHAIN, (chain(T), sum(T)))),
    "6 a let for what is used twice": (U("a", AGAIN, (T, 2 * sum(T))), U("b", LET, (T, 2 * sum(T)))),
    "7 a branch in place of a pair": (U("a", TUPLE, (T, signs, signed)), U("b", ARMS, (T, signs, signed))),
    "8 two entries in one turn": (U("a", UP, S), U("b", TWO, S)),
    "9 narrow numbers": (U("a", UP, (wide, sum(wide))), U("b", UP, S)),
    "10 a grant of the right size": (U("a", UP, S), U("b", UP, S, grant=10**6)),
    "10b short names": (renamed(U("a", UP, S), names), U("a", UP, S)),
    "11 rules 2, 3, 5 and 10 together": (U("a", SUM, S), U("b", CHAIN_FIRST, (chain(T), sum(T)), grant=10**6)),
}
if __name__ == "__main__":
    for name, two in PAIRS.items():
        if len(sys.argv) > 1 and name.split()[0] not in sys.argv[1:]:
            continue
        got = []
        for d in two:
            b = raw(d); paid = [None]
            e = rig.evaluator(b, f=lambda l: paid.__setitem__(0, l) if b'"committed_pair"' in l else None)
            c = rig.compiled(rig.image(b), b)
            assert e["exit"] == c["exit"] == 0 and e["sha256"] == c["sha256"], (name, e["err"], c["err"])
            assert b'"result":"truth.1(' in e["tail"][-2000:], (name, e["tail"][-300:])
            got.append(dict(lines=e["lines"], bytes=e["bytes"], paid=json.loads(paid[0])["committed_pair"], start=len(b), evaluator=e["cpu"], compiled=c["cpu"]))
        a, b = got
        print(json.dumps(dict(rule=name, lines=[a["lines"], b["lines"]], bytes=[a["bytes"], b["bytes"]], saved="%d%% of the lines, %d%% of the bytes" % tuple(round(100 - 100 * b[k] / a[k]) for k in ("lines", "bytes")),
                              work=[a["paid"][0], b["paid"][0]], construction=[a["paid"][1], b["paid"][1]], start=[a["start"], b["start"]])), flush=True)
