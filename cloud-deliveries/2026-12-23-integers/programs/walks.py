"""<n,s,edges>, points 0..n-1, edges <u,v,w>, by Bellman-Ford: walks.0(list of option.0 or option.1(distance)),
or walks.1(<>) if a cycle of negative cost can be reached from s."""
import random
from signs import *
N = ("option", 0, ())
STEP = lambda x: ("at", 0, x)      # a point u as a path: u steps at.0, then at.1
CH = {"at": 2, "walks": 2}
def some(x): return case("option", 1, x)

def common(add, cmp, zero, bad, start=lambda n, es: None, done=lambda d, b: d):
    b = start("n", "es"); b = zero if b is None else b
    return {
    "main": f("p", let("n", get("p", 0), let("es", call("edges", get("p", 2), size(get("p", 2)), lit(NONE)),
        let("b", b,
        call("check", "es", call("rounds", P("sub", "n", 2 if bad else 1), "es", call("init", "n", get("p", 1), "b", lit(NONE))), "b"))))),
    "edges": f("t i acc", of(P("compare", "i", 0), "order", {1: "acc"}, let("j", P("sub", "i", 1), let("e", get("t", "j"),
        call("edges", "t", "j", T(T(call("path", get("e", 0), lit(V("at", 1))), call("path", get("e", 1), lit(V("at", 1))), get("e", 2)), "acc")))))),
    "path": f("u acc", of(P("compare", "u", 0), "order", {1: "acc"}, call("path", P("sub", "u", 1), case("at", 0, "acc")))),
    "init": f("i s b acc", of(P("compare", "i", 0), "order", {1: "acc"}, let("j", P("sub", "i", 1),
        call("init", "j", "s", "b", T(of(P("compare", "j", "s"), "order", {1: some("b")}, lit(NONE)), "acc"))))),
    "rounds": f("k es d", of(P("compare", "k", 0), "order", {1: "d"},
        call("rounds", P("sub", "k", 1), "es", call("pass", "es", "d")))),
    "pass": f("es d", [([N, "d"], "d"), (["es", "d"], let("e", get("es", 0),
        call("pass", get("es", 1), call("relax", call("at", get("e", 0), "d"), "e", "d"))))]),
    "at": f("v d", [([STEP("r"), "d"], call("at", "r", get("d", 1))), (["v", "d"], get("d", 0))]),
    "relax": f("a e d", [([N, "e", "d"], "d"), ([("option", 1, "a"), "e", "d"], call("put", get("e", 1), add("a", get("e", 2)), "d"))]),
    "put": f("v c d", [([STEP("r"), "c", "d"], T(get("d", 0), call("put", "r", "c", get("d", 1)))),
        (["v", "c", "d"], T(call("min", "c", get("d", 0)), get("d", 1)))]),
    "min": f("c o", of("o", "option", {0: some("c"), 1: of(cmp("c", "x"), "order", {0: some("c")}, "o")}, bind="x")),
    # check: one more round; if a distance could still fall, there is a negative cycle
    "check": f("es d b", [([N, "d", "b"], case("walks", 0, done("d", "b"))), (["es", "d", "b"], let("e", get("es", 0),
        of(call("test", call("at", get("e", 0), "d"), get("e", 2), call("at", get("e", 1), "d")), "order",
           {0: lit(V("walks", 1))}, call("check", get("es", 1), "d", "b"))))]),
    # after n-1 rounds an edge from a point that was reached leads to one that was reached
    "test": f("a w o", [([("option", 1, "a"), "w", ("option", 1, "o")], cmp(add("a", "w"), "o")), (["a", "w", "o"], lit(V("order", 1)))])}

def prim(op): return lambda a, b: P(op, a, b)
def use(d): return lambda a, b: call(d, a, b)
def WITH(bad=False): return common(prim("iadd"), prim("icompare"), 0, bad)
def SIGNED(bad=False): return {**common(use("add"), use("cmp"), 0, bad), "add": ADD, "cmp": CMP, "diff": DIFF}
def PAIR(bad=False):
    return {**common(use("add"), use("cmp"), lit((0, 0)), bad),
        "add": f("a b", T(P("add", get("a", 0), get("b", 0)), P("add", get("a", 1), get("b", 1)))),
        "cmp": f("a b", P("compare", P("add", get("a", 0), get("b", 1)), P("add", get("b", 0), get("a", 1))))}
def OFFSET(bad=False):
    """Every distance is stored as distance + b. A distance after k rounds is the cost of a walk that uses each
    edge at most k times, so b = n * (sum of the |w| with w < 0) keeps all of them, also those of check, at 0 or more."""
    return {**common(use("move"), prim("compare"), 0, bad, lambda n, es: P("mul", n, call("fall", es, 0)), use("out")),
        "move": f("a w", [(["a", m("w")], P("sub", "a", "w")), (["a", "w"], P("add", "a", "w"))]),
        "fall": f("es s", [([N, "s"], "s"), (["es", "s"], call("fall", get("es", 1), call("less", get(get("es", 0), 2), "s")))]),
        "less": f("w s", [([m("w"), "s"], P("add", "s", "w")), (["w", "s"], "s")]),
        "out": f("d b", [([N, "b"], lit(NONE)), (["d", "b"], T(call("real", get("d", 0), "b"), call("out", get("d", 1), "b")))]),
        "real": f("o b", [([N, "b"], lit(NONE)), ([("option", 1, "a"), "b"], some(call("diff", "a", "b")))]),
        "diff": DIFF}

def inp(g): return lambda i: (i[0], i[1], tuple((u, v, g(w)) for u, v, w in i[2]))
M = {**CH, **MINUS}
VARIANTS = {"with": ("trial-integers", WITH, CH, inp(int)), "without": ("a4-pair", SIGNED, M, inp(enc)),
            "without-offset": ("a4-pair", OFFSET, M, inp(enc)),
            "without-pair": ("a4-pair", PAIR, CH, inp(lambda w: (max(w, 0), max(-w, 0))))}
R = random.Random(3)
def rnd(n, m_, b):   # costs c + h(v) - h(u) with c >= 0: many are negative, but no cycle is
    h = [R.randrange(b) for _ in range(n)]
    es = [(k, k+1) for k in reversed(range(n-1))]
    es += R.sample([(u, v) for u in range(n) for v in range(n) if u != v and (u, v) not in es], m_-n+1)
    return n, 0, tuple((u, v, R.randrange(b//2) + h[v] - h[u]) for u, v in es)
FIVE = ((3, 4, 2), (1, 2, 5), (1, 3, 8), (1, 4, -4), (2, 1, -2), (3, 2, -3), (3, 0, 2), (4, 2, 7), (0, 1, 6), (0, 3, 7))
INPUTS = {"5 points, 10 edges": (5, 0, FIVE), "1 point, no edge": (1, 0, ()), "late order": (4, 0, ((2, 3, -1), (1, 2, -1), (0, 1, -1))),
          "unreachable": (4, 1, ((1, 2, -3), (0, 1, -9), (3, 0, 1))),
          "negative cycle": (4, 0, ((0, 1, 1), (1, 2, -3), (2, 1, 2), (2, 3, 4))), "loop of cost -1": (1, 0, ((0, 0, -1),)),
          "cycle out of reach": (3, 0, ((0, 1, -2), (2, 2, -1))), "cycle of cost 0": (3, 0, ((0, 1, 3), (1, 2, -3), (2, 1, 3))),
          "8 points, 20 edges": rnd(8, 20, 100), "8 points, 64 bits": rnd(8, 20, 2**64)}
FAULT = "one round too few"
def answer(i):
    """By walks of at most k edges, for k up to 2n; a value that falls after k = n-1 has a negative cycle behind it."""
    n, s, es = i; d = [0 if v == s else None for v in range(n)]
    for k in range(2*n):
        new = d[:]
        for u, v, w in es:
            if d[u] is not None and (new[v] is None or d[u]+w < new[v]): new[v] = d[u]+w
        if k >= n-1 and new != d: return "cycle"
        d = new
    return d
def right(i, out):
    want = answer(i)
    if out == V("walks", 1): return want == "cycle"
    if out[:2] != ("walks", 0): return False
    out, got = out[2], []
    while out != NONE:
        got.append(None if out[0] == NONE else out[0][2]); out = out[1]
    got = [x[0]-x[1] if type(x) is tuple else x for x in got]   # the variant with pairs
    return got == want
