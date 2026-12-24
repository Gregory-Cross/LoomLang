"""holders.py EVALUATOR: n puts in a row on the newest tuple, and n puts on one tuple that is held to the end."""
import sys, json, kit, programs as P, compare
from kit import L
put, hd, iszero = P.put, P.hd, P.iszero
alone = {"main": (("x",), ("call", "go", ("get", "x", L(0)), ("get", "x", L(1)))),
  "go": (("i", "t"), iszero("i", ("len", "t"), ("let", "k", ("sub", "i", L(1)), ("call", "go", "k", put("t", "k", L(0))))))}
held = {"main": (("x",), ("call", "go", ("get", "x", L(0)), ("get", "x", L(1)), ("get", "x", L(1)))),
  "go": (("i", "t", "last"), iszero("i", ("len", "last"), ("let", "k", ("sub", "i", L(1)), ("call", "go", "k", "t", put("t", "k", L(0))))))}
for n in (16, 64, 256):
    for name, d in (("alone", alone), ("held", held)):
        t = compare.reference(sys.argv[1], kit.start(d, "main", (n, tuple(range(1, n + 1))), 10**9, 10**9, {}, "x-put-pair"))
        q = [e["event_debit"] for e in t["events"] if e["event"] == "put"]
        copy = n if name == "alone" else n * (n + 1)
        print(f"n={n:4} {name:5} answer {t['projection']['result']}, {len(q)} puts paid {[sum(x) for x in zip(*q)]}; a flat build that reuses writes {copy} cells")
