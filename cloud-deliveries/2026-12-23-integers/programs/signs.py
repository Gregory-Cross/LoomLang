"""Signed numbers without integers: n is the natural n, minus.0(m) is -m."""
from loom import *
MINUS = {"minus": 1}
def m(x): return ("minus", 0, x)          # the pattern
def neg(x): return case("minus", 0, x)    # the value
def enc(z): return z if z >= 0 else V("minus", 0, -z)

DIFF = f("a b", of(P("compare", "a", "b"), "order", {0: neg(P("sub", "b", "a"))}, P("sub", "a", "b")))
SUB = f("u v", [([m("a"), m("b")], call("diff", "b", "a")), ([m("a"), "b"], neg(P("add", "a", "b"))),
                (["a", m("b")], P("add", "a", "b")), (["a", "b"], call("diff", "a", "b"))])
ADD = f("u v", [([m("a"), m("b")], neg(P("add", "a", "b"))), ([m("a"), "b"], call("diff", "b", "a")),
                (["a", m("b")], call("diff", "a", "b")), (["a", "b"], P("add", "a", "b"))])
def four(op):   # product or exact quotient; a factor 0 can give minus.0(0)
    return [([m("a"), m("b")], op("a", "b")), ([m("a"), "b"], neg(op("a", "b"))),
            (["a", m("b")], neg(op("a", "b"))), (["a", "b"], op("a", "b"))]
MUL = f("u v", four(lambda a, b: P("mul", a, b)))
CMP = f("u v", [([m("a"), m("b")], P("compare", "b", "a")), ([m("a"), "b"], lit(V("order", 0))),
                (["a", m("b")], lit(V("order", 2))), (["a", "b"], P("compare", "a", "b"))])
MAG = f("z", [([m("a")], "a"), (["a"], "a")])
