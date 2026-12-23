"""Each separator of SEPARATORS.md that E3 can say, as a start. Answers and prices by hand from the page's text and EDITION.md:19-55.
usage: python3 -B separators.py [EVALUATOR]"""
import sys
import cases
from cases import A, D, F, READ, case, lines, seen
from kit import EMPTY, paid
C3 = (("a", 3), ("b", 2))
K = lambda v: ["k", v]; L = lambda x: ["l", x]
sub = lambda e: ["of", e, "a", [[0, "z", ["l", "z"]]], K(8)]
two = lambda *t: ("rules", ["q", "s"], list(t)); M = lambda i: ("matched", i); U = ("unmatched", None); N = ("unreached", None)
ID = ("root", ["z"], L("z"))
def g(name, defs, value, want, price=None, more=None, **o): case(name, defs, value, want, price, more, choices=C3, **o)
g("scope-outer", dict(d=D(["let", "x", K(2), ["let", "y", K(3), L("x")]])), 0, ("result", 2), (4, 0))
g("scope-inner", dict(d=D(["let", "x", K(2), ["let", "y", K(3), L("y")]])), 0, ("result", 3), (4, 0))
g("coverage-without", dict(d=D(K(0))), 0, ("result", 0), (2, 0)); g("coverage-with", dict(d=D(K(0)), u=ID), 0, ("result", 0), (2, 0))
g("position-1", dict(d=D(["of", READ, "a", [[1, "y", L("y")], [0, "z", K(0)]], K(5)])), A(1, 7), ("result", 7), (3, 0))
g("position-0", dict(d=D(["of", READ, "a", [[1, "y", L("y")], [0, "z", K(0)]], K(5)])), A(0, 7), ("result", 0), (3, 0))
g("else", dict(d=D(sub(READ))), A(1), ("result", 8), (3, 0)); g("outside", dict(d=D(sub(READ))), ("b", 1, EMPTY), ("result", cases.NONE), (2, 0))
EX = ["of", READ, "a", [[1, "y", K(7)], [0, "z", ["t", K(1), K(2)]]], K(5)]
g("exclusive-first", dict(d=D(EX)), A(1), ("result", 7), (3, 0), W=3, C=0); g("exclusive-second", dict(d=D(EX)), A(0), ("work",), (3, 0), W=3, C=0)
NEST = lambda r: ["of", READ, "a", [[1, "o", ["of", K(A(1, 3)), "a", [[1, "i", L(r)]], K(9)]]], K(9)]
g("nested-outer", dict(d=D(NEST("o"))), A(1, 2), ("result", 2), (4, 0)); g("nested-inner", dict(d=D(NEST("i"))), A(1, 2), ("result", 3), (4, 0))
LET = ["let", "x", K(1), L("x")]
g("let-W2", dict(d=D(LET)), 0, ("work",), (2, 0), W=2); g("let-W3", dict(d=D(LET)), 0, ("result", 1), (3, 0), W=3)
g("origin-g(f(x))", dict(d=D(["call", "g", ["call", "f", READ]]), f=ID, g=ID), 4, ("result", 4), (6, 0)); g("origin-g(x)", dict(d=D(["call", "g", READ]), g=ID), 4, ("result", 4), (4, 0))
PAIR = lambda a, b: ["let", "x", K(0), ["let", "y", K(1), ["t", L(a), L(b)]]]
g("operands-xy", dict(d=D(PAIR("x", "y"))), 0, ("result", "⟨0,1⟩"), (10, 3)); g("operands-yx", dict(d=D(PAIR("y", "x"))), 0, ("result", "⟨1,0⟩"), (10, 3))
g("operands-one-read", dict(d=D(["t", READ, READ])), 0, ("work",), (2, 0), W=2)
g("repeated-(x,x)", dict(d=D(["t", READ, READ])), 0, ("result", "⟨0,0⟩"), (8, 3)); g("repeated-(x)", dict(d=D(["t", READ])), 0, ("result", "⟨0⟩"), (5, 2))
g("pair-C-short", dict(d=D(["t", K(0)])), 0, ("construction",), (2, 0), W=5, C=1); g("pair-W-short", dict(d=D(["t", K(0)])), 0, ("work",), (2, 0), W=4, C=1); g("pair-exact", dict(d=D(["t", K(0)])), 0, ("result", "⟨0⟩"), (5, 2), W=5, C=2)
HEADS = two([["x", ("a", 0)], L("x")], [["x2", "y2"], L("y2")])
g("heads-second", dict(d=D(["call", "f", K(2), READ]), f=HEADS), A(1), ("result", "a.1(⟨⟩)"), (5, 0), seen(sel=[M(1)])); g("heads-first", dict(d=D(["call", "f", K(2), READ]), f=HEADS), A(0), ("result", 2), (5, 0), seen(sel=[M(0)]))
DEEP = F([[("a", 1, ("a", 0))], K(1)], [["v"], K(0)])
g("nested-empty", dict(d=D(cases.CALL), f=DEEP), A(1, A(0)), ("result", 1), (4, 0)); g("nested-zero", dict(d=D(cases.CALL), f=DEEP), A(1, A(0, 0)), ("result", 0), (4, 0))
ONE = F([[("a", 0)], K(1)]); CK = ["call", "f", K(A(1))]
g("no-match-W3", dict(d=D(CK), f=ONE), 0, ("failure", "f", ["a.1(⟨⟩)"]), (3, 0), seen(sel=[U]), W=3); g("no-match-W2", dict(d=D(CK), f=ONE), 0, ("work",), (2, 0), seen(sel=[N]), W=2)
R1, R2 = [("a", 1, ("a", 0))], [("a", 1, "x")]
def headers(n):
    def f(r):
        s = lines(r, "rule-selection")[-1]; k = sum(a["access"] == "pattern-header" and a["payload_depth"] == 0 for part in (*s["rejected"], s["selected"]) for a in part["accesses"]); return True if k == n else k
    return f
g("inspected-twice", dict(d=D(cases.CALL), f=F([R1, K(1)], [R2, L("x")])), A(1, A(2)), ("result", "a.2(⟨⟩)"), (4, 0), headers(2)); g("inspected-once", dict(d=D(cases.CALL), f=F([R2, L("x")])), A(1, A(2)), ("result", "a.2(⟨⟩)"), (4, 0), headers(1))
g("subject-failure-W3", dict(d=D(sub(CK)), f=ONE), 0, ("failure", "f", ["a.1(⟨⟩)"]), (3, 0), seen(cuts=0), W=3); g("subject-cut-W2", dict(d=D(sub(CK)), f=ONE), 0, ("work",), (2, 0), seen(cuts=1), W=2)
SC = F([[("a", 1, "x")], L("x")], [["x2"], L("x2")])
g("rule-scope-2", dict(d=D(cases.CALL), f=SC), A(1, 2), ("result", 2), (4, 0)); g("rule-scope-3", dict(d=D(cases.CALL), f=SC), 3, ("result", 3), (4, 0))
TAIL = lambda e: F([[("a", 1, "x")], e], [[("a", 0)], K(EMPTY)])
g("tail-plain", dict(d=D(cases.CALL), f=TAIL(["call", "f", L("x")])), cases.S(2), ("result", "⟨⟩"), (8, 0)); g("tail-wrapped", dict(d=D(cases.CALL), f=TAIL(["t", ["call", "f", L("x")]])), cases.S(2), ("result", "⟨⟨⟨⟩⟩⟩"), (14, 4))
g("creator-failure", dict(d=D(cases.CALL), f=F([R2, ["call", "f", L("x")]])), cases.S(2), ("failure", "f", ["a.0(⟨⟩)"]), (7, 0))
def linked(d, a):
    def f(r): p = r["end"]["projection"]; return True if "selected_debit" not in p or (p["selected_debit"], p["available"]) == (d, a) else (p["selected_debit"], p["available"])
    return f
for after, w, d in (("before-quote", 1, 0), ("hold", 1, 0), ("commit", 2, 1)):
    g("hook-" + after, dict(d=D(K(4))), 0, ("cause",), (w, 0), linked([d, 0], [9 - d, 9]), W=10, C=9, select="d.n0", schedule=dict(selection=["d", "n0", 1], after=after, cause="c"))
g("sample-first", dict(d=D(["t", READ, K(1)])), 0, ("result", "⟨0,1⟩"), (8, 3), linked([1, 0], [8, 9]), W=10, C=9, select="d.n1")
g("sample-unreached", dict(d=D(["of", READ, "a", [[1, "y", K(7)]], K(5)])), A(1), ("result", 7), (3, 0), linked([0, 0], [7, 9]), W=10, C=9, select="d.n3")
print("separators that differ:", cases.bad); sys.exit(cases.bad > 0)
