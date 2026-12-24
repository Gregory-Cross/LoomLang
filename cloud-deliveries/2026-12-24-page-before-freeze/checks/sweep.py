"""Prices, constructions, S and D of checks/numbers.py against the evaluator.   sweep.py E4-FOLDER EVALUATOR"""
import sys, itertools, contextlib, io
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, __file__.rsplit("/", 1)[0]); EV = sys.argv[2]
with contextlib.redirect_stdout(io.StringIO()): import numbers12 as N
import odd; sys.argv[1] = EV
P = [(op, x, y) for op in ("mul", "divmod", "shl", "shr", "and", "or", "xor") for x, y in itertools.product((0, 1, 2, 3, 5, 8, 13, 64, 200), (0, 1, 2, 3, 4, 7, 9, 31))]
def one(t):
    op, x, y = t; pool = {"q": 99999, "x": x}; b = "x" if x == y else "y"; pool[b] = y
    row, w, c, q = N.price(op, x, y); bad = []
    def at(W, C):
        d = odd.doc(pool=pool, grant={"W": W + 3, "C": C}, program=odd.prog({"n": ["prim", op, ["a", "b"]], "a": ["literal", "x"], "b": ["literal", b]})); return next(z for z in odd.go(d)[1] if z["occurrence"] == "n")
    paid = at(w, c)
    if paid["event_debit"] != [w, c]: bad.append((t, paid["requested"], w, c))
    if at(w - 1, c)["phase"] not in ("WorkCheck", "PairCheck") or c and at(w, c - 1)["phase"] not in ("ConstructionCheck", "PairCheck"): bad.append((t, "edge"))
    if not q or row in ("divmod.zero", "divmod.short", "shl.zero"): return bad
    for C in (0, 3, 6):
        W = w - 1; e = at(W, C); v = e["fragments"][1]["width_evidence"]; s = N.S(op, q["a"], q["b"]); D = {max(0, i - C) for i in s}
        lo = lambda k: (v[k]["members"][0], v[k]["members"][-1]) if v[k]["kind"] == "set" else (v[k]["lower"], v[k]["upper"])
        if op == "shl" and q["b"] >= N.bits(W) + 2: bad.append((t, "certified?")); continue
        cls = "sufficient" if max(D) == 0 else "short" if min(D) > 0 else "undetermined"; x1 = min(s) if len(s) == 1 else None; d1 = min(D) if len(D) == 1 else None
        if (lo("possible_widths"), lo("deficit_image"), v["classification"], v["exact_width"], v["exact_deficit"], v["minimum"], e["requested"], e["deficits"]) != ((min(s), max(s)), (min(D), max(D)), cls, x1, d1, min(D), [w, x1], [1, d1]): bad.append((t, C, v))
    return bad
with ThreadPoolExecutor(4) as pool: r = list(pool.map(one, P))
bad = [b for x in r for b in x]; print(len(P), "pairs of operands, differences:", bad[:5]); sys.exit(bool(bad))
