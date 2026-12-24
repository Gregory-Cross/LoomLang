"""<x,y> to <g,s,t> with g = gcd(x,y) >= 0 and s*x + t*y = g. Only s is carried; t = (g - s*x)/y."""
from math import gcd
import random
from signs import *

def WITH(bad=False):
    return {
    "main": f("p", let("x", get("p", 0), let("y", get("p", 1), let("r", call("loop", "x", "y", 1, 0),
        T(get("r", 0), get("r", 1), call("quot", P("idivmod", P("iadd" if bad else "isub", get("r", 0), P("imul", get("r", 1), "x")), "y"))))))),
    "loop": f("r0 r1 s0 s1", call("step", P("idivmod", "r0", "r1"), "r0", "r1", "s0", "s1")),
    "step": f("d r0 r1 s0 s1", [   # division by 0 gives undefined.0: the end of the loop
        ([("undefined", 0, ()), "g", "r1", "s", "s1"],
         of(P("icompare", "g", 0), "order", {0: T(P("ineg", "g"), P("ineg", "s"))}, T("g", "s"))),
        (["d", "r0", "r1", "s0", "s1"],
         call("loop", "r1", get("d", 1), "s1", P("isub", "s0", P("imul", get("d", 0), "s1"))))]),
    "quot": f("d", [([("undefined", 0, ())], 0), (["d"], get("d", 0))])}

def COMPARE(bad=False):
    """WITH, but the loop asks for r1 = 0 as the two programs without integers must."""
    d = WITH(bad); del d["step"]
    d["loop"] = f("r0 r1 s0 s1", of(P("icompare", "r1", 0), "order", {1: call("end", "r0", "s0")}, let("d", P("idivmod", "r0", "r1"),
        call("loop", "r1", get("d", 1), "s1", P("isub", "s0", P("imul", get("d", 0), "s1"))))))
    d["end"] = f("g s", of(P("icompare", "g", 0), "order", {0: T(P("ineg", "g"), P("ineg", "s"))}, T("g", "s")))
    return d

BY = f("z n", [([m("a"), "n"], call("neg", "n")), (["a", "n"], "n")])   # n with the sign of z
def SIGNED(bad=False):
    return {
    "main": f("p", let("x", get("p", 0), let("y", get("p", 1), let("a", call("mag", "x"), let("b", call("mag", "y"),
        let("r", call("loop", "a", "b", 1, 0),
        T(get("r", 0), call("by", "x", get("r", 1)),
          call("by", "y", call("quot", call("add" if bad else "sub", get("r", 0), call("mul", get("r", 1), "a")), "b"))))))))),
    "loop": f("r0 r1 s0 s1", of(P("compare", "r1", 0), "order", {1: T("r0", "s0")},
        let("d", P("divmod", "r0", "r1"),
            call("loop", "r1", get("d", 1), "s1", call("sub", "s0", call("mul", "s1", get("d", 0))))))),
    "mul": f("s q", [([m("a"), "q"], neg(P("mul", "a", "q"))), (["a", "q"], P("mul", "a", "q"))]),
    "quot": f("n b", [([m("a"), "b"], neg(get(P("divmod", "a", "b"), 0))), (["a", "b"], get(P("divmod", "a", "b"), 0))]),
    "sub": SUB, "diff": DIFF, "mag": MAG, "by": BY, **({"add": ADD} if bad else {}),
    "neg": f("z", [([m("a")], "a"), (["a"], of(P("compare", "a", 0), "order", {1: 0}, neg("a")))])}

def PARITY(bad=False):
    """The s alternate in sign, so two loops that call each other know it: no sign is stored."""
    def loop(other, i):
        return f("r0 r1 s0 s1", of(P("compare", "r1", 0), "order", {1: T("r0", "s0", lit(V("truth", i)))},
            let("d", P("divmod", "r0", "r1"),
                call(other, "r1", get("d", 1), "s1", P("add", "s0", P("mul", "s1", get("d", 0)))))))
    def end(i, op, s, t):
        return ([("truth", i, ()), "x", "y", "g", "s", "a", "b"],
                T("g", call(s, "x", "s"), call(t, "y", get(P("divmod", P(op, P("mul", "s", "a"), "g"), "b"), 0))))
    return {
    "main": f("p", let("x", get("p", 0), let("y", get("p", 1), let("a", call("mag", "x"), let("b", call("mag", "y"),
        let("r", call("even", "a", "b", 1, 0),
        call("end", get("r", 2), "x", "y", get("r", 0), get("r", 1), "a", "b"))))))),
    "even": loop("odd", 0), "odd": loop("even", 1),
    "end": f("k x y g s a b", [end(0, "sub", "anti" if bad else "by", "anti"), end(1, "add", "anti", "by")]),
    "by": BY, "anti": f("z n", [([m("a"), "n"], "n"), (["a", "n"], call("neg", "n"))]), "mag": MAG,
    "neg": f("n", of(P("compare", "n", 0), "order", {1: 0}, neg("n")))}

VARIANTS = {"with": ("trial-integers", WITH, {}, tuple), "with-compare": ("trial-integers", COMPARE, {}, tuple),
            "without": ("a4-pair", SIGNED, MINUS, lambda i: tuple(map(enc, i))),
            "without-parity": ("a4-pair", PARITY, MINUS, lambda i: tuple(map(enc, i)))}
R = random.Random(1)
def big(k): return R.getrandbits(k) | 1 << k-1
INPUTS = {"240,-46": (240, -46), "0,0": (0, 0), "-12,0": (-12, 0), "0,-5": (0, -5), "-7,-7": (-7, -7), "3,100": (3, 100), "3,-5": (3, -5),
          "-89,55": (-89, 55), "32 bits": (-big(32), big(32)), "128 bits": (big(128), -big(128))}
FAULT = "g + s*x in place of g - s*x at the end; without-parity: wrong sign of s after an even number of steps"
def right(i, out):
    g, s, t = out
    return g == gcd(*i) and s*i[0] + t*i[1] == g
