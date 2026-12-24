"""<z,k> to <z mod 2^k, z shifted right by k with floor, parity of z>, z any integer."""
from signs import *
def WITH(bad=False):   # by division
    return {"main": f("p", let("z", get("p", 0), let("d", P("idivmod", "z", P("shl", 1, get("p", 1))),
        T(get("d", 0 if bad else 1), get("d", 0), get(P("idivmod", "z", 2), 1)))))}
def low(ones): return P("xor", ones, P("and", "u", ones))
def FLIP(bad=False):   # by the digits of u = -1-z, which is a natural if z is negative
    return {"main": f("p", let("z", get("p", 0), let("k", get("p", 1), let("ones", P("sub", P("shl", 1, "k"), 1),
        of(P("icompare", "z", 0), "order", {0: call("below", P("isub", -1, "z"), "k", "ones")},
           T(P("and", "z", "ones"), P("shr", "z", "k"), P("and", "z", 1))))))),
        "below": f("u k ones", T(P("and", "u", "ones") if bad else low("ones"), P("isub", -1, P("shr", "u", "k")), low(1)))}
def SIGNED(bad=False):
    return {"main": f("p", let("k", get("p", 1), call("go", get("p", 0), "k", P("sub", P("shl", 1, "k"), 1)))),
        "go": f("z k ones", [([m("a"), "k", "ones"], call("below", P("sub", "a", 1), "k", "ones")),
            (["a", "k", "ones"], T(P("and", "a", "ones"), P("shr", "a", "k"), P("and", "a", 1)))]),
        "below": f("u k ones", T(P("and", "u", "ones") if bad else low("ones"), neg(P("add", P("shr", "u", "k"), 1)), low(1)))}
VARIANTS = {"with": ("trial-integers", WITH, {}, tuple), "with-digits": ("trial-integers", FLIP, {}, tuple),
            "without": ("a4-pair", SIGNED, MINUS, lambda i: (enc(i[0]), i[1]))}
INPUTS = {"-13,2": (-13, 2), "13,2": (13, 2), "0,3": (0, 3), "-1,4": (-1, 4), "-8,3": (-8, 3), "-5,0": (-5, 0), "-3,8": (-3, 8),
          "-(3^40),20": (-3**40, 20), "-(3^160),100": (-3**160, 100)}
FAULT = "the low digits aren't complemented (with: quotient in place of remainder)"
def right(i, out): z, k = i; return out == (z % 2**k, z >> k, z % 2)
