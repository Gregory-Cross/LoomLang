"""Determinant of an n by n matrix, a tuple of rows, by Bareiss elimination without fractions.
Lists are <head,tail> and option.0. A pivot row k places down is moved up by k row swaps."""
from fractions import Fraction
import random
from signs import *
N = ("option", 0, ())

def common(cross, zero, div, neg_, bad):
    return {
    "main": f("m", let("n", size("m"), call("find", call("rows", "m", "n", "n", lit(NONE)), lit(NONE), lit(V("truth", 0)), lit(NONE)))),
    "rows": f("m n i acc", of(P("compare", "i", 0), "order", {1: "acc"}, let("j", P("sub", "i", 1),
        call("rows", "m", "n", "j", T(call("list", get("m", "j"), "n", lit(NONE)), "acc"))))),
    "list": f("t i acc", of(P("compare", "i", 0), "order", {1: "acc"}, let("j", P("sub", "i", 1),
        call("list", "t", "j", T(get("t", "j"), "acc"))))),
    # find: the first row with a head that isn't 0; back holds the rows passed, prev the last pivot
    "find": f("rs back k prev", [([N, N, "k", "prev"], 1), ([N, "back", "k", "prev"], 0),
        (["rs", "back", "k", "prev"], let("r", get("rs", 0), let("p", get("r", 0), of(zero("p"), "order",
            {1: call("find", get("rs", 1), T("r", "back"), "k" if bad else call("flip", "k"), "prev")},
            call("clear", call("onto", "back", get("rs", 1)), "p", get("r", 1), "k", "prev")))))]),
    "flip": f("k", [([("truth", 0, ())], lit(V("truth", 1))), (["k"], lit(V("truth", 0)))]),
    "onto": f("back rs", [([N, "rs"], "rs"), (["back", "rs"], call("onto", get("back", 1), T(get("back", 0), "rs")))]),
    "clear": f("rs p ys k prev", [([N, "p", "ys", ("truth", 0, ()), "prev"], "p"), ([N, "p", "ys", "k", "prev"], neg_("p")),
        (["rs", "p", "ys", "k", "prev"], call("find", call("each", "rs", "p", "ys", "prev"), lit(NONE), "k", "p"))]),
    "each": f("rs p ys prev", [([N, "p", "ys", "prev"], lit(NONE)), (["rs", "p", "ys", "prev"], let("r", get("rs", 0),
        T(call("row", get("r", 1), "ys", get("r", 0), "p", "prev"), call("each", get("rs", 1), "p", "ys", "prev"))))]),
    "row": f("xs ys h p prev", [([N, "ys", "h", "p", "prev"], lit(NONE)), (["xs", "ys", "h", "p", "prev"],
        T(call("div", cross("p", get("xs", 0), "h", get("ys", 0)), "prev"),
          call("row", get("xs", 1), get("ys", 1), "h", "p", "prev")))]),
    "div": f("u v", [(["n", N], "n")] + div)}   # the first round has no pivot before it

def WITH(bad=False):
    return common(lambda p, x, h, y: P("isub", P("imul", p, x), P("imul", h, y)), lambda p: P("icompare", p, 0),
                  [(["n", "d"], get(P("idivmod", "n", "d"), 0))], lambda p: P("ineg", p), bad)
def SIGNED(bad=False):
    return {**common(lambda p, x, h, y: call("sub", call("mul", p, x), call("mul", h, y)), lambda p: P("compare", call("mag", p), 0),
                     four(lambda a, b: get(P("divmod", a, b), 0)), lambda p: call("neg", p), bad),
            "mul": MUL, "sub": SUB, "diff": DIFF, "mag": MAG, "neg": f("z", [([m("a")], "a"), (["a"], neg("a"))])}

def mat(g): return lambda i: tuple(tuple(map(g, r)) for r in i)
VARIANTS = {"with": ("trial-integers", WITH, {}, mat(int)), "without": ("a4-pair", SIGNED, MINUS, mat(enc))}
R = random.Random(2)
def rnd(n, b): return tuple(tuple(R.randrange(-b, b+1) for _ in range(n)) for _ in range(n))
INPUTS = {"3x3": ((2, -3, 1), (-4, 0, 5), (7, -1, -6)), "0x0": (), "1x1 (-5)": ((-5,),), "3x3 zeros": ((0,)*3,)*3,
          "3x3 singular": ((1, -2, 3), (-2, 4, -6), (5, 0, -1)), "3x3 swaps": ((0, 0, -2), (0, 3, 1), (-4, 1, 1)),
          "2x2 swap": ((0, -3), (2, 5)), "minus.0(0) inside": ((-2, 1, 3), (0, 0, 5), (4, 1, 1)),
          "4x4": rnd(4, 9), "6x6": rnd(6, 99), "4x4, 64 bits": rnd(4, 2**64)}
FAULT = "a row swap doesn't flip the sign"
def det(a):
    a = [list(map(Fraction, r)) for r in a]; d = Fraction(1)
    for c in range(len(a)):
        k = next((r for r in range(c, len(a)) if a[r][c]), None)
        if k is None: return 0
        if k != c: a[c], a[k] = a[k], a[c]; d = -d
        d *= a[c][c]
        for r in range(c+1, len(a)):
            q = a[r][c]/a[c][c]; a[r] = [x - q*y for x, y in zip(a[r], a[c])]
    return d
def right(i, out): return type(out) is int and out == det(i)
