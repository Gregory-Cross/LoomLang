"""Compares my listing with the author's, program by program. The author's lister.py is imported as data source only (the set is the result under review).
usage: setcmp.py DELIVERY_DIR"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enum0383 as mine
sys.path.insert(0, sys.argv[1]); import lister
def tr(t):
    k = t[0]
    if k == "lit": return ("lit", str(t[1]))
    if k == "empty": return ("unit",)
    if k == "var": return ("var", t[1])
    if k == "length": return ("length", tr(t[1]))
    if k in ("tuple1", "tuple2"): return ("tuple",) + tuple(map(tr, t[1:]))
    if k in ("case0", "case1"): return ("case", int(k[4]), tr(t[1]))
    if k[-1] == "*": return ("rep", k[:-1], tr(t[1]))
    if k in ("add", "sub", "compare"): return ("prim", k, tr(t[1]), tr(t[2]))
    if k in ("get", "let"): return (k, tr(t[1]), tr(t[2]))
    if k == "a01": return ("of", tr(t[1]), ((0, tr(t[2])), (1, tr(t[3]))), None)
    return ("of", tr(t[1]), ((int(k[1]), tr(t[2])),), tr(t[3]))
def theirs(n):
    for t in lister.roots(n): yield {"call": "plain", "rule": "rule1", "rules": "rule2"}.get(t[0], "main"), tr(t[1]) if t[0] in ("call", "rule", "rules") else tr(t)
for closed, label in ((mine.CLOSED, "my first reading (literal empty)"), ([("lit", "0"), ("lit", "1"), ("lit", "2"), ("unit",)], "with the empty formation")):
    mine.CLOSED[:] = closed; mine.memo.clear(); print(label)
    for n in range(1, 5):
        a = set(mine.core(n)); l = list(theirs(n)); b = set(l); print(" size", n, "mine", len(a), "author", len(b), "of", len(l), "listed; only mine", len(a - b), "only author", len(b - a))
