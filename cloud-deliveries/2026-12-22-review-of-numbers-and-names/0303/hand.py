"""The twelve hand prices of EXPECTED.md against the reference evaluator, the own evaluator and the REPORT's formulas.
Run: python3 -B hand.py REF PROGRAM.json"""
import json, sys
from lib import *
prog = json.load(open(sys.argv[2])); ev = Eval(prog); B = P(E)
H = [("neg", [Z(0)], 35, 4, 10, P(0)), ("neg", [Z(5)], 69, 7, 12, N(4)), ("add", [Z(3), Z(-4)], 81, 5, 21, N(0)), ("sub", [Z(2), Z(5)], 111, 8, 23, N(2)),
     ("cmp", [Z(-2), Z(7)], 19, 2, 13, O(0)), ("mul", [Z(2), Z(-2)], 529, 44, 87, N(3)), ("div", [Z(-5), Z(2)], 550, 46, 89, T(N(2), P(1))),
     ("div", [Z(-2), Z(0)], 51, 7, 18, T(P(0), N(1))), ("add", [B, Z(3)], 24, 2, 15, P(NONE)), ("check", [Z(7), Z(2), Z(3), Z(1)], 697, 56, 111, 1),
     ("check", [B, Z(0), Z(0), B], 82, 4, 24, NONE), ("mul", [Z(0), B], 48, 4, 19, P(0))]
bad = 0
for i, (op, a, W, C, n, v) in enumerate(H, 1):
    r = reference(sys.argv[1], document(prog, call(op, a))); x = ev.run(call(op, a)); good = r == (text(v), W, C, n)
    f = formula(op, a) if op == "fromnat" or all(map(proper, a)) else "none given"
    bad += not good or r != (text(x[0]),) + x[1:] or (f != "none given" and f != (W, C))
    print(i, op, " ".join(map(text, a)), "| hand", (text(v), W, C, n), "| reference", r, "| formula", f, "| hand right:", good)
print("rows in which any of the four differ:", bad)
