"""Two cheaper programs for the question of B, both on edition 3, each row still one entry per digit.

chain:  a row is a chain of cases, one case per digit. Rules take a digit off for nothing.
tuples: the input of B's own bit version, but one comparison less at each step and no helper calls."""
from loomkit import Case, program
END, NIL = Case("bits", 0, ()), Case("rows", 0, ())
def chain(bits):
    c = END
    for b in reversed(bits): c = Case("bits", 1 + b, c)
    return c
def rows(rs):
    c = NIL
    for r in reversed(rs): c = Case("rows", 1, (r, c))
    return c
Z, O, E = (lambda x: ("bits", 1, x)), (lambda x: ("bits", 2, x)), ("bits", 0)
T, F = ("truth", 1), ("truth", 0)
YES, NO = ("lit", Case("truth", 1, ())), ("lit", Case("truth", 0, ()))
ODD, EVEN = YES, NO
call = lambda *a: ("call", *a)
COUNTS = {"bits": 3, "rows": 2, "claim": 2, "linear": 2}
CHAIN = program({
 # input ⟨rows, claim⟩; claim.0(x) solves, claim.1(y) marks the rows that add up to 0 = 1
 "main": (["p"], ("of", ("get", "p", 1), "claim", {0: call("sat", ("get", "p", 0), "@"), 1: call("first", ("get", "p", 0), "@")}, NO)),
 "sat": [([("rows", 0), "x"], call("whole", "x")),
         ([("rows", 1, "cell"), "x"], call("next", call("row", ("get", "cell", 0), "x", EVEN), ("get", "cell", 1), "x")), (["a", "b"], NO)],
 "next": [([T, "rest", "x"], call("sat", "rest", "x")), (["a", "b", "c"], NO)],
 "whole": [([E], ("lit", Case("linear", 0, ()))), ([Z("x")], call("whole", "x")), ([O("x")], call("whole", "x")), (["a"], NO)],
 # the digits of a row against those of x; the last digit of the row is the right side
 "row": [([Z("r"), Z("x"), "p"], call("row", "r", "x", "p")), ([Z("r"), O("x"), "p"], call("row", "r", "x", "p")), ([O("r"), Z("x"), "p"], call("row", "r", "x", "p")),
         ([O("r"), O("x"), F], call("row", "r", "x", ODD)), ([O("r"), O("x"), T], call("row", "r", "x", EVEN)),
         ([Z(E), E, F], YES), ([O(E), E, T], YES), (["a", "b", "c"], NO)],
 "first": [([("rows", 1, "cell"), "y"], call("unsat", ("mk", "rows", 1, "cell"), "y", call("zeros", ("get", "cell", 0)))), (["a", "b"], NO)],
 "zeros": [([Z("r")], ("mk", "bits", 1, call("zeros", "r"))), ([O("r")], ("mk", "bits", 1, call("zeros", "r"))), ([E], ("lit", END)), (["a"], NO)],
 "unsat": [([("rows", 1, "cell"), O("y"), "s"], call("unsat", ("get", "cell", 1), "y", call("sum", "s", ("get", "cell", 0)))),
           ([("rows", 1, "cell"), Z("y"), "s"], call("skip", call("same", "s", ("get", "cell", 0)), ("get", "cell", 1), "y", "s")),
           ([("rows", 0), E, "s"], call("last", "s")), (["a", "b", "c"], NO)],
 "skip": [([T, "rest", "y", "s"], call("unsat", "rest", "y", "s")), (["a", "b", "c", "d"], NO)],
 "same": [([Z("a"), Z("b")], call("same", "a", "b")), ([Z("a"), O("b")], call("same", "a", "b")), ([O("a"), Z("b")], call("same", "a", "b")),
          ([O("a"), O("b")], call("same", "a", "b")), ([E, E], YES), (["a", "b"], NO)],
 "sum": [([Z("a"), Z("b")], ("mk", "bits", 1, call("sum", "a", "b"))), ([O("a"), O("b")], ("mk", "bits", 1, call("sum", "a", "b"))),
         ([Z("a"), O("b")], ("mk", "bits", 2, call("sum", "a", "b"))), ([O("a"), Z("b")], ("mk", "bits", 2, call("sum", "a", "b"))), ([E, E], ("lit", END)), (["a", "b"], NO)],
 "last": [([Z("s")], call("last", "s")), ([O(E)], ("lit", Case("linear", 1, ()))), (["a"], NO)],
}, COUNTS)
def chain_input(n, rs, mode, w):
    bit = lambda x, k: [(x >> i) & 1 for i in range(k)]
    return (rows([chain(bit(r, n + 1)) for r in rs]), Case("claim", mode, chain(bit(w, len(rs) if mode else n))))
