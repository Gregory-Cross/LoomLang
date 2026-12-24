"""The certificate checker of examples/09-shortest-walk as it is, and with its pairs <p,q> for p-q changed to integers."""
import json, pathlib
from loom import *
import walks
OLD = json.loads((pathlib.Path(__file__).resolve().parents[3] / "examples/09-shortest-walk/program.json").read_text())
CH = dict(map(tuple, OLD["declarations"]))

def decompile():
    """The program of the example as expressions of loom.py; the entry `check` is called main."""
    def val(l):
        x = OLD["pool"][l]
        return x if type(x) is int else V(x[1], x[3], val(x[4])) if x[0] == "case" else tuple(map(val, x[1]))
    name = lambda d: "main" if d == "check" else d
    def body(S, s):
        x = S[s]; k = x[0]; go = lambda t: body(S, t)
        if k == "local": return x[1].split(".")[1]
        if k == "literal": return lit(val(x[1]))
        if k == "prim": return P(x[1], *map(go, x[2]))
        if k == "call": return call(name(x[1]), *map(go, x[2]))
        if k == "tuple": return T(*map(go, x[1]))
        if k == "get": return get(go(x[1]), go(x[2]))
        if k == "length": return size(go(x[1]))
        if k == "case": return case(x[1], x[2], go(x[3]))
        if k == "let": return let(s, go(x[1]), go(x[2]))
        return of(go(x[1]), x[2], {i: go(b) for i, b in x[3]}, x[4] and go(x[4]))
    return {name(d): (x["parameters"], body(x["sites"], x["root"])) for d, x in OLD["program"]["definitions"].items()}

NO, YES = lit(V("truth", 0)), lit(V("truth", 1))
def all_(*xs):   # truth.0 at the first test that fails, else the last expression
    return xs[0] if len(xs) == 1 else of(xs[0], "truth", {0: NO, 1: all_(*xs[1:])})
def ends(w, at): return all_(call("eq", size(w), 2), call("eq", get(w, 0), at), YES)
def point(A, i): return get(A, P("sub", i, 1))
def OLDPAIRS(bad=False):
    d = decompile()
    if bad: d["ineq"] = f("b a w", d["ineq"][1])
    return d
def WITH(bad=False):
    """Seven definitions change and three small ones come in; the other nineteen stay."""
    one = lambda A, i: call("eq", point(get("c", A), i), 1)
    return {**decompile(),
    "ile": f("a b", of(P("icompare", "a", "b"), "order", {2: NO}, YES)),
    "ieq": f("a b", of(P("icompare", "a", "b"), "order", {1: YES}, NO)),
    "ilt": f("a b", of(P("icompare", "a", "b"), "order", {0: YES}, NO)),
    "signed": f("x", call("ile", "x", "x")),
    "ineq": f("b a w" if bad else "a b w", call("ile", "b", P("iadd", "a", "w"))),
    "boundedWalk": f("G m ids limit start", let("l", size("ids"), all_(call("le", "l", "limit"),
        call("walk", "G", "m", "ids", "l", 0, "start", 0)))),
    "walk": f("G m ids len i cur c", of(P("compare", "i", "len"), "order", {0: let("j", get("ids", "i"), all_(call("vertex", "j", "m"),
        let("e", point("G", "j"), all_(call("eq", get("e", 0), "cur"),
        call("walk", "G", "m", "ids", "len", P("add", "i", 1), get("e", 1), P("iadd", "c", get("e", 2))))))), 1: T("cur", "c"), 2: NO})),
    "finite": f("G n m s t c", all_(call("eq", size("c"), 5), let("S", get("c", 1), let("Tt", get("c", 2), let("Pp", get("c", 3), all_(
        call("mask", "S", "n"), call("mask", "Tt", "n"), call("pot", "Pp", "n"),
        *(call("eq", point(A, i), 1) for A in ("S", "Tt") for i in "st"), call("ieq", point("Pp", "s"), 0),
        call("edgesFinite", "G", "m", 0, "S", "Tt", "Pp"), let("d", point("Pp", "t"),
        let("w", call("boundedWalk", "G", "m", get("c", 4), P("sub", "n", 1), "s"), all_(ends("w", "t"),
        call("ieq", get("w", 1), "d"), case("shortest", 0, "d"))))))))),),
    "negative": f("G n m s t c", all_(call("eq", size("c"), 5), let("x", get("c", 1), all_(call("vertex", "x", "n"),
        call("lt", 0, size(get("c", 3))), let("v", call("boundedWalk", "G", "m", get("c", 2), P("sub", "n", 1), "s"), all_(ends("v", "x"),
        let("w", call("boundedWalk", "G", "m", get("c", 3), "n", "x"), all_(ends("w", "x"), call("ilt", get("w", 1), 0),
        let("z", call("boundedWalk", "G", "m", get("c", 4), P("sub", "n", 1), "x"), all_(ends("z", "t"), lit(V("unbounded", 0)))))))))))),
    }

def enc(g):
    def go(i):
        n, s, t, es, c, _ = i
        c = (0, c[1], c[2], tuple(map(g, c[3])), c[4]) if c[0] == 0 else c
        return n, s, t, tuple((u, v, g(w)) for u, v, w in es), c
    return go
def pair(z): return max(z, 0), max(-z, 0)
VARIANTS = {"with": ("trial-integers", WITH, CH, enc(int)), "without": ("a4-pair", OLDPAIRS, CH, enc(pair))}

def certify(i, t):
    """A true certificate for the point t (counted from 0) of an input of walks.py in which every point can be reached."""
    n, s, es = i; d = walks.answer(i); path, v = [], t
    while v != s:    # no cycle of cost 0 in the graphs used here
        k = next(k for k, (a, b, w) in enumerate(es) if b == v and d[a]+w == d[v]); path.insert(0, k+1); v = es[k][0]
    return n, s+1, t+1, tuple((u+1, v+1, w) for u, v, w in es), (0, (1,)*n, (1,)*n, tuple(d), tuple(path)), ("shortest", d[t])
W = walks.INPUTS
INPUTS = {"5 points, 10 edges": certify(W["5 points, 10 edges"], 4),
          "input-1 of the example": (2, 1, 2, ((1, 2, 2),), (0, (1, 1), (1, 1), (0, 2), (1,)), ("shortest", 2)),
          "input-2, a wrong claim": (2, 1, 2, ((1, 2, 2),), (0, (1, 1), (1, 1), (0, 3), (1,)), None),
          "negative cycle": (4, 1, 4, ((1, 2, 1), (2, 3, -3), (3, 2, 2), (3, 4, 4)), (2, 2, (1,), (2, 3), (2, 4)), "unbounded"),
          "cycle of cost 0, a wrong claim": (3, 1, 3, ((1, 2, 3), (2, 3, -3), (3, 2, 3)), (2, 2, (1,), (2, 3), (2,)), None),
          "8 points, 20 edges": certify(W["8 points, 20 edges"], 7), "8 points, 64 bits": certify(W["8 points, 64 bits"], 7)}
FAULT = "the inequality along an edge is read from v to u"
def right(i, out):
    if i[5] is None: return out == V("truth", 0)
    if i[5] == "unbounded": return out == V("unbounded", 0)
    z = i[5][1]; return out in (V("shortest", 0, z), V("shortest", 0, pair(z)))
