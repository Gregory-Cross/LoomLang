"""Six programs that a reader worked out by hand from PAGE.md alone, with that reader's numbers. python3 -B blind.py EVALUATOR"""
import sys
from against import differs, record
from alive import Run
from write import program

T = lambda *e: ("t", *e)
o = lambda e: ("c", "option", 1, e)
five = {"main": (("x",), ("of", ("call", "t", "x"), "order", {2: ("u", ("len", T("u", "u", "x")))}, T("x"))), "t": (("y",), ("let", "k", T("y", "y"), ("compare", "y", 4)))}
P = [
    ({"main": (("x",), T(("call", "f", "x"), ("add", ("call", "f", "x"), ("call", "f", "x")))), "f": (("y",), ("let", "s", ("add", "y", "y"), ("get", "s", 0)))}, 2,
     "0+0+1 0+1+2 0+3+3 0+1+3 0+4+3 0+1+4 0+5+3 0+1+3", [["tuple", []], ["case", "option", 2, 0, 0], ["tuple", [1, 1]]]),
    ({"main": (("x",), ("call", "up", "x", T())), "up": (("n", "a"), ("of", ("compare", "n", 0), "order", {1: ("e", "a")}, ("let", "m", ("sub", "n", 1), ("call", "up", "m", T("m", "a")))))}, 2,
     "0+0+1 0+1+1 1+1+2 1+3+2 1+3+1 2+3+3 5+3+2 5+3+1 6+3+3 9+3+2", [["natural", 0], ["natural", 1], ["tuple", []], ["tuple", [1, 2]], ["tuple", [0, 3]]]),
    ({"main": (("x",), ("let", "d", ("divmod", "x", 3), T(("get", "d", 1), ("call", "h", ("get", "d", 0)), ("divmod", 5, ("get", "d", 1))))), "h": (("y",), o("y"))}, 9,
     "0+0+1 0+1+6 6+1+4 6+5+2 8+1+3 11+1+4", [["natural", 0], ["natural", 3], ["case", "option", 2, 1, 1], ["natural", 5], ["tuple", [0, 3]], ["tuple", [0, 2, 4]]]),
    ({"main": (("x",), ("both", "add", ("call", "q", T("x")))), "q": (("t",), ("call", "r", ("get", "t", 0))), "r": [([("option", 1, "v")], "v"), (["w"], ("mul", "w", "w"))]}, 3,
     "0+0+1 0+1+2 2+1+2 2+3+2 2+5+4 4+1+2 6+1+3 6+4+2 6+6+4 8+1+5", [["natural", 18]]),
    (five, 6, "0+0+1 0+1+2 0+3+3 3+3+2 0+1+4 4+1+2", [["natural", 3]]),
    (five, 4, "0+0+1 0+1+2 0+3+3 3+3+2 0+1+2", [["natural", 4], ["tuple", [0]]]),
    ({"main": (("x",), ("call", "b", ("call", "b", "x"))), "b": (("y",), ("get", T("y"), 0))}, 5, "0+0+1 0+1+2 0+3+2 0+1+2 0+3+2", [["natural", 5]]),
]
bad = 0
for k, (defs, x, hand, blocks) in enumerate(P, 1):
    doc = program(defs, x, 10**6)
    a = Run(doc).run()
    have = " ".join(f"{e['values']}+{e['calls']}+{e['growth']}" for e in a.events if e["check"])
    d = differs(doc, record(sys.argv[1], doc)[1], a)
    ok = have == hand and a.end["blocks"] == blocks and not d
    bad += not ok
    print("equal" if ok else "DIFFERENT", k, "" if have == hand else f"counter {have}\n   reader  {hand}", d or "")
sys.exit(bool(bad))
