"""Small checks: sites of the program that proper integers never reach; exact and one-short grants; a proposed test for "is an integer".
Also: the author's predicted rows against the reviewer's model and prices, and mul with the operands exchanged.
Run: python3 -B extra.py REF PROGRAM.json PREDICTIONS-01.jsonl ..."""
import copy, itertools, json, sys
from collections import Counter
from lib import *
REF, prog = sys.argv[1], json.load(open(sys.argv[2])); D = prog["program"]["definitions"]
hit = set()
class Seen(Eval):
    def ev(s, f, G, k, env): hit.add((f, k)); return Eval.ev(s, f, G, k, env)
ev = Seen(prog); B = [Z(z) for z in range(-6, 7)]; wrongprice = n = 0
for op in OPS:
    for a in ([(v,) for v in (range(7) if op == "fromnat" else B)] if op in ("fromnat", "neg", "size") else itertools.product(B, repeat=4 if op == "check" else 2)):
        x = ev.run(call(op, a)); n += 1; wrongprice += tuple(x[1:3]) != formula(op, a) or x[0] != model(op, a)
sites = {(f, k) for f in D for k in D[f]["sites"]}; miss = sites - hit
print("all calls with every |z| <= 6:", n, "| value or REPORT price wrong:", wrongprice)
print("sites", len(sites), "never reached", len(miss), "by definition:", dict(Counter(f for f, _ in miss)))
def under(f, k):
    g = D[f]["sites"][k]; o = g[0]; kids = {"let": g[1:3], "call": g[-1], "prim": g[-1], "tuple": g[-1], "get": g[1:], "case": g[3:]}.get(o, [])
    if o == "case_of": kids = [g[1]] + [b for _, b in g[3]]
    return {(f, k)}.union(*(under(f, j) for j in kids))
dead = set()
for f in D:
    for k, g in D[f]["sites"].items():
        s = D[f]["sites"][g[1]] if g[0] == "case_of" else 0
        if s and s[:2] == ["prim", "compare"] and D[f]["sites"][s[2][1]] == ["literal", "zero"]: dead |= under(f, g[3][0][1])
print("sites under an arm 'x < 0' of a compare with 0:", len(dead), "| unreached and not of that kind:", sorted(miss - dead))
print("analyses", sum(g[0] == "case_of" for f in D for g in D[f]["sites"].values()), "definitions", len(D), "called from nowhere:",
      set(D) - {g[1] for f in D for g in D[f]["sites"].values() if g[0] == "call"} - {"main"})
bad = 0
for op, a in (("neg", [Z(0)]), ("sub", [Z(2), Z(5)]), ("cmp", [Z(-2), Z(7)]), ("mul", [Z(2), Z(-2)]), ("div", [Z(-5), Z(2)]), ("div", [Z(-2), Z(0)]), ("check", [Z(7), Z(2), Z(3), Z(1)])):
    W, C = formula(op, a); r = [reference(REF, document(prog, call(op, a), W=w, C=c)) for w, c in ((W, C), (W - 1, C), (W, C - 1))]
    bad += not (r[0][0] == text(model(op, a)) and '"axis": "work"' in r[1][0] and '"axis": "construction"' in r[2][0])
    if op == "neg": print("neg(0) one short in W, in C:", r[1], r[2])
print("7 calls at the exact grant and one short in W and in C, unexpected outcomes:", bad)
# PROPOSED guard: rule heads tell an order from none, so a program can ask whether a value is a proper integer
def guard(less):
    var = lambda x: ["var", x]; con = lambda c, j, x: ["con", c, j, [var(x)]]
    row = lambda i: {"s%d0" % i: ["call", "isorder", ["s%d1" % i]], "s%d1" % i: ["prim", "compare", ["s%d2" % i, "s%d3" % i]], "s%d2" % i: ["local", "isint.r%d.x" % i], "s%d3" % i: ["literal", "zero"]}
    return {"entry": "main", "definitions": {"main": {"parameters": ["v"], "root": "s0", "sites": {"s0": ["call", "isint", ["s1"]], "s1": ["local", "main.v"]}},
        "isint": {"parameters": ["v"], "rules": [{"patterns": [con("zrow", 0, "x")], "body": "s00"}, {"patterns": [con("zrow", 1, "x")], "body": "s10"}, {"patterns": [var("x")], "body": "s2"}],
                  "sites": {**row(0), **row(1), "s2": ["literal", "zero"]}},
        "isorder": {"parameters": ["o"], "rules": [{"patterns": [con("order", j, "x")], "body": "t%d" % j} for j in range(3) if j not in less] + [{"patterns": [var("x")], "body": "t9"}],
                    "sites": {**{"t%d" % j: ["literal", "one"] for j in range(3) if j not in less}, "t9": ["literal", "zero"]}}}}
V = [Z(0), Z(1), Z(-1), Z(-2), Z(1 << 90), P(E), N(E), P(NONE), N(Z(5)), P(T(1, 2)), 4, 0, E, T(1), NONE, ("c", "option", 1, 3), O(1), ("c", "truth", 0, E), ("c", "zcmd", 0, 3)]
for name, less in (("guard", ()), ("planted, order.2 forgotten", (2,))):
    r = [reference(REF, document(prog, v, defs=guard(less))) for v in V]
    print(name, "| values", len(V), "| wrong answers", sum(x[0] != str(int(proper(v))) for x, v in zip(r, V)), "| prices (W, C) for 0, 1, 2^90:", r[0][1:3], r[1][1:3], r[4][1:3])
rows = [json.loads(l) for f in sys.argv[3:] for l in open(f)]; wrong = 0
for r in rows:
    a = r["args"] if r["op"] == "fromnat" else list(map(Z, r["args"])); x = Eval(prog).run(call(r["op"], a))
    wrong += (r["shown"], r["W"], r["C"], r["E"]) != (text(model(r["op"], a)), *formula(r["op"], a), x[3])
print("author's predicted rows:", len(rows), "| different from the reviewer's value, price or event count:", wrong, "| with a wrong shape:", sum(not isinstance(z, int) for r in rows for z in r["args"]))
for a in ([Z(3), Z(1 << 127)], [Z(1 << 127), Z(3)]): r = reference(REF, document(prog, call("mul", a))); print("reference, mul, operand bits", [bits(v[3]) for v in a], r[1:], "formula", formula("mul", a))
for v in (Z(-4),): f = reference(REF, document(prog, call("fromnat", [v]))); print("fromnat(-4) =", f[0], "| size of that =", reference(REF, document(prog, call("size", [P(v)])))[0])
