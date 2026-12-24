"""A measuring aid, not an example: the check of a proof that a system has no solution, on edition 4, a row one number, but the list of rows and the marks as chains."""
from loomkit import Case, program
from bits import chain, rows, Z, O, E, call, NO
R1 = ("rows", 1, "cell"); r, rest = ("get", "cell", 0), ("get", "cell", 1)
step = lambda s: ("of", ("compare", r, "lim"), "order", {0: call("none", rest, "y", "lim", "top", s)}, NO)
PACKED2 = program({
 "main": (["p"], call("none", ("get", "p", 1), ("get", "p", 2), ("shl", 1, ("add", ("get", "p", 0), 1)), ("shl", 1, ("get", "p", 0)), 0)),
 "none": [([R1, Z("y"), "lim", "top", "s"], step("s")), ([R1, O("y"), "lim", "top", "s"], step(("xor", "s", r))),
          ([("rows", 0), E, "lim", "top", "s"], ("of", ("compare", "s", "top"), "order", {1: ("lit", Case("linear", 1, ()))}, NO)), (["a", "b", "c", "d", "e"], NO)],
}, {"bits": 3, "rows": 2, "linear": 2})
def packed2_input(n, rs, y): return (n, rows(rs), chain([y >> i & 1 for i in range(len(rs))]))
