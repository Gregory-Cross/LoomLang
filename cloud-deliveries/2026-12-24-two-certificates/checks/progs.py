"""The two shorter programs."""
from loom import *
YES, NO = ("k", ("case", "truth", 1, ())), ("k", ("case", "truth", 0, ()))
# 23. A clause is <p, q>: digit v of p says that variable v stands in it, digit v of q that its negation does. A step is a clause with the numbers of earlier clauses behind it.
def minus(d, i, f): return let("d" + str(i), get(d, i), P("xor", "d" + str(i), P("and", "d" + str(i), f)))
def one(r, y): return eq(P("and", r, sub(r, 1)), 0, y, NO)
REFUTE = [
    Def("clauses", "T i", eq("i", 0, YES, let("k", sub("i", 1), let("c", get("T", "k"), eq(length("c"), 2, cmp(P("or", get("c", 0), get("c", 1)), 0, less=NO, other=call("clauses", "T", "k")), NO))))),
    Def("follows", "T k c j p q",
        let("i", get("c", "j"), lt("i", "k", let("d", get("T", "i"), let("a", minus("d", 0, "p"), let("b", minus("d", 1, "q"),
            eq("a", 0, eq("b", 0, YES, one("b", call("follows", "T", "k", "c", add("j", 1), P("or", "p", "b"), "q"))),
                       eq("b", 0, one("a", call("follows", "T", "k", "c", add("j", 1), "p", P("or", "q", "a"))), NO))))), NO))),
    Def("steps", "T k", let("c", get("T", "k"), let("p", get("c", 0), let("q", get("c", 1), call("next", call("follows", "T", "k", "c", 2, "p", "q"), "T", "k", P("or", "p", "q")))))),
    Def("next", "said T k c", rules=[([("truth", 1), "T", "k", "c"], eq("c", 0, 1, call("steps", "T", add("k", 1)))), (["said", "T", "k", "c"], tup("k"))]),
    Def("begin", "said T m", rules=[([("truth", 1), "T", "m"], call("steps", "T", "m")), (["said", "T", "m"], K(0))]),
    Def("main", "x", eq(length("x"), 2, call("begin", call("clauses", get("x", 1), get("x", 0)), get("x", 1), get("x", 0)), 0))]
# 24. A coefficient is <a, b>, for a - b. Everything is evaluated at one point: variable i is 2^(s*t^i).
SQUARES = [
    Def("place", "e j b t n", eq("j", 0, "n", let("k", sub("j", 1), let("d", get("e", "k"), lt("d", "b", call("place", "e", "k", "b", "t", add(mul("n", "t"), "d")), K(())))))),
    Def("poly", "p i b t s A B C", eq("i", 0, tup("A", "B", "C"), let("k", sub("i", 1), let("u", get("p", "k"), eq(length("u"), 3,
        let("a", get("u", 0), let("c", get("u", 1), let("z", mul("s", call("place", get("u", 2), length(get("u", 2)), "b", "t", 0)),
            call("poly", "p", "k", "b", "t", "s", add("A", P("shl", "a", "z")), add("B", P("shl", "c", "z")), add("C", add("a", "c")))))), K(())))))),
    Def("squares", "W i h t s A B C", eq("i", 0, eq(P("shr", "C", "s"), 0, eq("A", "B", 1, 0), 3), let("k", sub("i", 1), let("r", get("W", "k"), eq(length("r"), 3, eq(get("r", 1), 0,
        let("w", get("r", 0), let("v", call("poly", get("r", 2), length(get("r", 2)), "h", "t", "s", 0, 0, 0), let("a", get("v", 0), let("b", get("v", 1), let("c", get("v", 2), let("m", mul("a", "b"),
            call("squares", "W", "k", "h", "t", "s", add("A", mul("w", add("m", "m"))), add("B", mul("w", add(mul("a", "a"), mul("b", "b")))), add("C", mul("w", mul("c", "c"))))))))))
        , 2), 4))))),
    Def("main", "x", eq(length("x"), 4, let("h", get("x", 0), let("s", get("x", 1), lt(0, "h", let("t", sub(add("h", "h"), 1), let("v", call("poly", get("x", 2), length(get("x", 2)), "t", "t", "s", 0, 0, 0),
        call("squares", get("x", 3), length(get("x", 3)), "h", "t", "s", get("v", 0), get("v", 1), get("v", 2)))), 3))), 4))]
def clause(c): return (sum(1 << (v - 1) for v in {x for x in c if x > 0}), sum(1 << (-v - 1) for v in {x for x in c if x < 0}))
def refutation(formula, steps): return (len(formula), tuple(clause(c) for c in formula) + tuple(clause(c) + tuple(h) for c, h in steps))
def poly(p): return tuple((max(c, 0), max(-c, 0), tuple(e)) for c, e in p)
def squares(p, W):
    top = lambda p: max([x for _, e in p for x in e] or [0]); size = lambda p: sum(abs(c) for c, _ in p)
    h = max([(top(p) + 1) // 2] + [top(q) for _, q in W]) + 1; s = (size(p) + sum(abs(w) * size(q) ** 2 for w, q in W)).bit_length()
    return (h, s, poly(p), tuple((max(w, 0), max(-w, 0), poly(q)) for w, q in W))
refute, sos = program(REFUTE), program(SQUARES)
if __name__ == "__main__":
    F = [[1, 2], [-1, 2], [1, -2], [-1, -2]]
    print(run(refute, refutation(F, [([2], [0, 1]), ([], [4, 2, 3])])))
    print(run(refute, refutation(F, [([2], [0, 1]), ([], [4, 2])])))
    Q = [(1, [(1, [1, 0, 0]), (-1, [0, 1, 0])]), (1, [(1, [0, 1, 0]), (-1, [0, 0, 1])]), (1, [(1, [0, 0, 1]), (-1, [1, 0, 0])])]
    T = [(2, [2]), (2, [0, 2]), (2, [0, 0, 2]), (-2, [1, 1]), (-2, [0, 1, 1]), (-2, [1, 0, 1])]
    print(run(sos, squares(T, Q))); print(run(sos, squares(T[1:], Q)))
