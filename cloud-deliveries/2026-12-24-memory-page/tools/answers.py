"""What each answer to questions 1 and 2 makes of the same small programs. python3 -B answers.py"""
import json
from calls import Calls
from names import Names
from write import program
import compare, gen
opt = lambda v: ("#", "option", 1, v)
P = {"⟨g(x),g(x)⟩, g(y)=y+1, x=3": ({"main": (("x",), ("t", ("call", "g", "x"), ("call", "g", "x"))), "g": (("y",), ("add", "y", 1))}, 3),
 "let t=⟨x⟩ in i(x)": ({"main": (("x",), ("let", "t", ("t", "x"), ("call", "i", "x"))), "i": (("y",), "y")}, 7),
 "let t=⟨x⟩ in ⟨i(x)⟩": ({"main": (("x",), ("let", "t", ("t", "x"), ("t", ("call", "i", "x")))), "i": (("y",), "y")}, 7),
 "let t=⟨x⟩ in let u=t[0] in ⟨u,u⟩": ({"main": (("x",), ("let", "t", ("t", "x"), ("let", "u", ("get", "t", 0), ("t", "u", "u"))))}, 7)}
def turn(n):
    f = lambda to: (("n",), ("of", ("compare", "n", 0), "order", {2: ("_", ("call", to, ("sub", "n", 1)))}, "n"))
    return {"main": (("x",), ("call", "a", "x")), "a": f("b"), "b": f("a")}, n
for n in (100, 200, 400): P["two definitions in turn, %d" % n] = turn(n)
for name, (p, x) in P.items():
    doc = program(p, x); print(name)
    for label, r in [("page", Names(doc, "scope")), ("1B written", Calls(doc, "written")), ("1C calls only", Calls(doc, "one")), ("2B replaces", Names(doc, "hand")), ("2C last read", Names(doc, "last"))]:
        r.run(); seq = ["%d+%d" % (e["values"] + e["calls"], e["growth"]) for e in r.events if e["check"]]
        print("   %-14s largest %5d   %s" % (label, r.largest, ", ".join(seq) if len(seq) < 12 else ""))
import sys
more = less = n = 0
for i in range(3000):
    d, _ = gen.draw(i); a, b, c = (Names(d, r).run().largest for r in ("scope", "hand", "last"))
    if "stop" in Names(d, "scope").run().end: continue
    n += 1; more += b > a; less += b < a
print("drawn programs that finish:", n, " 2B asks more:", more, " less:", less)
def text(k): return 1 if k == 0 else 2 * text(k - 1) + 3
blocks = [["natural", 7]] + [["tuple", [i, i]] for i in range(18)]
print("18 doublings, the answer: in full", text(18), "signs, as a list", len(json.dumps(blocks, separators=(",", ":"))))
