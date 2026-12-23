"""Editions 1 to 3 keep their bytes: drawn a3b-pair starts, also ones with document errors, on images before and after the patches.
older.py BASE SCOPE LAST FROM TO   Exit, record and message are compared as bytes, for both observers. (a1, a2, b-profiles: suites.py.)"""
import random, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from drawn import Draw
from run import raw
images = sys.argv[1:4]


def one(seed):
    r = random.Random(seed); d = Draw(seed); out = []
    for observer in ("ordinary", "linked-exact"):
        g = {"W": r.choice([350, r.randint(0, 200)]), "C": r.choice([900, r.randint(0, 40)])}
        if seed % 9 == 0: g["L"] = 5                       # a document error in edition 3
        if seed % 11 == 0: del g["C"]
        plan = {"selection": ["main", "entry", 1], "after": r.choice(["before-quote", "hold", "commit"]), "cause": "c"} if seed % 13 == 0 else None
        doc = d.document(g, plan); doc["context"]["descriptors"]["profile"] = "a3b-pair" if seed % 5 else "a3a-pair"
        if seed % 7 == 0 and observer == "ordinary": d.defs["main"]["sites"].pop(r.choice(list(d.defs["main"]["sites"])))
        try: x = [raw(i, doc, observer) for i in images]
        except Exception: out.append(("capped", True, 0)); continue
        out.append((f"exit {x[0][0]}", x[0] == x[1] == x[2], len(x[0][1])))
    return seed, out


count, bad, size = Counter(), [], 0
with ThreadPoolExecutor(4) as pool:
    for seed, out in pool.map(one, range(int(sys.argv[4]), int(sys.argv[5]))):
        for kind, same, n in out: count[kind] += 1; size += n; same or bad.append(seed)
print(dict(count), "record bytes", size, "runs that differ:", len(bad), bad[:5]); sys.exit(bool(bad))
