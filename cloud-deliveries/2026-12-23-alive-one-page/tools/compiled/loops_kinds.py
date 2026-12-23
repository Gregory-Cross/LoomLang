"""B: memory of self tail call loops. const: each turn makes one pair that dies at once; list: builds n nested pairs, returned as its length;
listout: the same, returned whole; nat: a sum that doubles n times (one natural of n bits)."""
import sys, rig
from rig import lab, programs
E = programs.EQUAL
L = lambda b: ("if", "x", 0, {E: "l"}, ("turn", ("sub", "x", 1), b))
main = lambda e: (["x"], e)
kinds = dict(
    const=lambda n: dict(main=main(("turn", "x", 0)), turn=(["x", "l"], L(("tuple", "x", "x")))),
    list=lambda n: dict(main=main(("length", ("turn", "x", ("tuple",)))), turn=(["x", "l"], L(("tuple", "x", "l")))),
    chain1=lambda n: dict(main=main(("length", ("turn", "x", ("tuple",)))), turn=(["x", "l"], L(("tuple", "l")))),
    listout=lambda n: dict(main=main(("turn", "x", ("tuple",))), turn=(["x", "l"], L(("tuple", "x", "l")))),
    nat=lambda n: dict(main=main(("length", ("tuple", ("turn", "x", 1)))), turn=(["x", "l"], L(("add", "l", "l")))))
def doc(kind, n): return programs.start(kinds[kind](n), n, kind)
def dbl(k):
    b = "a%d" % k
    for j in range(k, 0, -1):
        s = "a%d" % (j - 1) if j > 1 else "x"
        b = ("let", "a%d" % j, ("tuple", s, s), b)
    return programs.start(dict(main=(["x"], b)), 5, "dbl%d" % k)
