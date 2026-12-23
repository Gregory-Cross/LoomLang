"""Planted faults: each test of the program (an analysis on truth with the no-branch `false`) is dropped in turn, and each branch
order is changed; the battery of mutate.py must notice. Prints the ones that nobody notices."""
import collections, copy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from mutate import battery
cases = [(x, valid(x)) for seed in (7, 8) for _, x, _ in battery(seed, 250, 40)]
def hand(n, s, t, E, c): x = graph(n, s, t, E, c); cases.append((x, valid(x)))
# by hand: each one thing that random edits seldom hit
hand(2, 1, 1, [], (0, (1, 0), (1, 0), ((0, 0), (0, 0)), ()))
hand(1, 1, 1, [(1, 1, 0)], (0, (1,), (1,), ((0, 0),), (1,)))                 # path longer than n-1
hand(1, 1, 1, [(1, 1, -1)], (2, 1, (1,), (1,), ())); hand(1, 1, 1, [(1, 1, -1)], (2, 1, (), (1,), (1,)))
hand(1, 1, 1, [(1, 1, -1)], (2, 1, (), (1, 1), ()))
hand(2, 1, 2, [(1, 1, -1)], (2, 1, (), (1,), ())); hand(2, 2, 1, [(1, 1, -1)], (2, 1, (), (1,), ()))
hand(2, 1, 2, [(1, 2, 0), (2, 2, 0)], (2, 2, (1,), (), ())); hand(2, 1, 2, [(1, 2, 0), (2, 2, 0)], (2, 2, (1,), (2,), ()))
hand(1, 1, 1, [], (0, (1,), (1,), ((3, 0),), ())); hand(1, 1, 1, [], (0, (1,), (1,), ((0, 3),), ()))
hand(2, 1, 2, [], (0, (1, 0), (0, 1), ((0, 0), (0, 0)), ()))
hand(2, 1, 2, [(1, 2, 1)], (0, (1, 1), (0, 1), ((0, 0), (1, 0)), (1,)))      # T not closed, s missing
hand(2, 1, 2, [(1, 2, 1)], (0, (1, 0), (1, 1), ((0, 0), (1, 0)), (1,)))
hand(2, 1, 1, [(2, 1, 5)], (0, (1, 0), (1, 0), ((0, 0), (0, 0)), ()))         # only T not closed
hand(2, 1, 1, [(1, 2, 5)], (0, (1, 0), (1, 0), ((0, 0), (0, 0)), ()))         # only S not closed
right = build(PROGRAM); assert all(decode(right(x)[0]) == v for x, v in cases)
print("cases", len(cases), "accepted", sum(v is not None for _, v in cases))
def noticed(p):
    f = build(p)
    for i, (x, v) in enumerate(cases):
        try: got = decode(f(x)[0])
        except (Exception, RecursionError): return i, "other result or no end"
        if got != v: return i, "accepts too much" if v is None else "wrong or refused"
    return None
tally = collections.Counter(); silent = []
def nofalse(st, k): return st[k] == ["literal", "false"]
for d, df in PROGRAM["definitions"].items():
    for s, k in df["sites"].items():
        plans = []
        if k[0] == "case_of" and k[2] == "truth" and nofalse(df["sites"], k[3][0][1]): plans = [("test dropped", ["let", k[1], k[3][1][1]])]
        elif k[0] == "case_of" and k[2] in ("truth", "order"):
            for i, j in ((0, 1), (1, 2), (0, 2)):
                if j < len(k[3]) and df["sites"][k[3][i][1]] != df["sites"][k[3][j][1]]:
                    b = copy.deepcopy(k[3]); b[i][0], b[j][0] = b[j][0], b[i][0]; plans.append((f"branches {i},{j} swapped", [*k[:3], sorted(b), k[4]]))
        for what, new in plans:
            p = copy.deepcopy(PROGRAM); st = p["definitions"][d]["sites"]
            if what == "test dropped":                                       # the no-branch leaves the tree
                p["definitions"][d]["sites"][s] = new; del st[k[3][0][1]]
            else: st[s] = new
            r = noticed(p); tally[(what.split()[0], r[1] if r else "NOT NOTICED")] += 1
            if not r: silent.append((d, s, what, json.dumps(df["sites"][k[1]])))
print(dict(tally)); print("not noticed:"); [print(" ", *x) for x in silent]
