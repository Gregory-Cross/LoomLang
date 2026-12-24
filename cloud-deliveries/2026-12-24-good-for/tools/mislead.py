"""The attempts of 02-predictions.md. usage: mislead.py EVALUATOR A_PROGRAM B_PACKED B_TUPLE C_PROGRAM PRIMES.jsonl"""
import json, sys
from loomkit import Case, start, run
from primes import cert
ev = sys.argv[1]; A, B, BT, C = (json.load(open(p)) for p in sys.argv[2:6]); P = {r["digits"]: r for r in map(json.loads, open(sys.argv[6]))}[100]
leaf = Case("pcert", 0, ()); node = lambda g, *rows: Case("pcert", 1, (g, tuple(rows))); two = (2, 1, 3, leaf)
prime = lambda n, c: (n, Case("claim", 0, c)); three = node(2, (2, 1, 1, leaf)); five = node(2, (2, 2, 2, leaf)); seven = node(3, (2, 1, 3, leaf), (3, 1, 2, three))
def fermat(q):   # a right certificate for a small prime
    if q == 2: return leaf
    f, x, k = [], q - 1, 2
    while x > 1:
        e = 0
        while x % k == 0: x //= k; e += 1
        if e: f.append((k, e))
        k += 1
    g = next(g for g in range(2, q) if all(pow(g, (q - 1) // r, q) != 1 for r, _ in f))
    return node(g, *((r, e, (q - 1) // r, fermat(r)) for r, e in f))
def tree(n, g, f): return node(g, *((q, e, (n - 1) // q, fermat(q)) for q, e in f))
g2 = ((0, 0), (0, 1), (1, 0)); big = cert(P["proof"]); short = Case("pcert", 1, (big.content[0], big.content[1][:-1]))
no, opt = "truth.0(⟨⟩)", "option.0(⟨⟩)"
runs = {
 "A": (A, "a4-pair", [("a1", (2, 2, g2, ((0, 0),), (), (0, 1)), 0), ("a2", (2, 2, g2, ((0, 1), (1, 0)), (1,), (1,)), 0), ("a3", (2, 2, g2, ((0, 1), (1, 1)), (0, 1), ()), 0),
   ("a4", (2, 2, g2, ((0, 0), (0, 1)), (0, 1), ()), 0), ("a5", (2, 2, g2, ((0, 0), (0, 0)), (0, 1), ()), 0), ("a6", (2, 2, g2, ((0, 1), (1, 0)), (0, 0), ()), 0),
   ("a7", (2, 2, g2, ((0, 1), (1, 0)), (0, 1)), 0), ("a8", (2, 2, 3, ((0, 1),), (0,), ()), 0), ("a9", (2, 2, ((0, 1, 1),), ((0, 1),), (0,), ()), 0), ("a10", (1, 1, ((0, 1),), ((0, 1),), (0,), ()), 0),
   ("a11", ((2,), 2, g2, ((0, 1), (1, 0)), (0, 1), ()), 0), ("a12", 7, 0), ("a13", (0, 0, (), (), (), ()), 1), ("a14", (2**4000, 2**4000, ((5, 9),), ((5, 9),), (5,), ()), 1),
   ("a15", (3, 3, ((0, 1), (1, 2), (0, 2)), ((0, 1),), (0,), ()), 0)]),
 "B": (B, "a4-pair", [("b1", (2, (7, 1), 0, 0), no), ("b2", (2, (7, 1), 1, 1), no), ("b3", (1, (3,), 0, 3), no), ("b4", (1, (7,), 0, 1), no), ("b5", (1, (3,), 2, 1), no), ("b6", (1, (3,), 0, (1,)), opt),
   ("b7", (1, ((1, 1),), 0, 1), opt), ("b8", (1, (3,), 0), no), ("b9", 5, opt), ("b10", (0, (1,), 1, 1), "linear.1(⟨⟩)"), ("b11", (3, (), 0, 5), "linear.0(⟨⟩)"), ("b12", (3, (), 1, 0), no), ("b13", (1, 3, 0, 1), opt),
   ("b14", (3, (7,), 0, 0), "linear.0(⟨⟩)"), ("b16", (10**30, (), 0, 0), "Stopped: work"), ("b17", (1, (1, 3, 3), 1, 6), no)]),
 "B, bits": (BT, "a4-pair", [("b15", (3, ((1, 1, 1),), 0, (0, 0, 0)), no)]),
 "C": (C, "a4-pair", [("c1", prime(341, tree(341, 2, [(2, 2), (5, 1), (17, 1)])), no), ("c2", prime(561, tree(561, 2, [(2, 4), (5, 1), (7, 1)])), no), ("c3", prime(7, node(3, (6, 1, 1, leaf))), no),
   ("c4", prime(7, node(3, (3, 1, 2, three), (2, 1, 3, leaf))), no), ("c5", (7, Case("claim", 1, (1, 7))), no), ("c6", (91, Case("claim", 1, (7, 13))), "composite.0(⟨⟩)"), ("c7", ((7,), Case("claim", 0, seven)), opt),
   ("c8", prime(3, leaf), no), ("c9", prime(2, leaf), "prime.0(⟨⟩)"), ("c10", prime(1, leaf), no), ("c11", prime(7, node(3, (2, 2, 3, leaf), (3, 1, 2, three))), no), ("c12", prime(7, node(3, (2, 6, 3, leaf), (3, 1, 2, three))), no),
   ("c13", (7,), no), ("c14", (7, Case("claim", 2, ())), "unknown.0(⟨⟩)"), ("c15", prime(7, node(3, (2, 1, 3), (3, 1, 2, three))), no), ("c16", prime(7, node(3, ((2,), 1, 3, leaf))), opt), ("c17", (7, Case("claim", 0, 5)), opt),
   ("c18", prime(P["n"] + 2, big), no), ("c19", prime(P["n"], short), no)])}
bad = 0; print("| | Predicted | Seen | Work |\n|---|---|---|---:|")
for title, (doc, prof, rows) in runs.items():
    for name, v, want in rows:
        r = run(ev, start(doc, v, prof, 10**9, 10**9), 60); ok = r["answer"] == want; bad += not ok
        print(f"| {name} | {want} | {r['answer']}{'' if ok else ' **other than predicted**'} | {r.get('work', '')} |")
print("other than predicted:", bad)
