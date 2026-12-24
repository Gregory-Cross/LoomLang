"""four.py HERE A FIRST N : starts of edition 3 with the emitter and the runtime of the tree in LOOM_REPO: does the checker say yes, and does the image print that?"""
import sys; sys.path.insert(0, sys.argv[1])
from look import *
from collections import Counter
import random_starts
A = Path(sys.argv[2]); ck = load(A / "checker.py"); n = Counter()
S = [(c.name, c.with_suffix(".json").read_bytes(), c.read_bytes()) for c in [*(A / "bases").glob("*.c"), *(A / "holes").glob("yes-*.c")]] if sys.argv[3] == "1" else []
for s in range(int(sys.argv[3]), int(sys.argv[3]) + int(sys.argv[4])):
    d = random_starts.make(s, ["add", "sub", "compare"], "a3b-pair" if s % 4 else "a3a-pair", big=s % 3 == 0)
    if any("rules" in f for f in d["program"]["definitions"].values()): continue
    S.append((d["start"], a1_emit.written(d), None))
for name, raw, old in S:
    try: t = lab.text(raw)
    except Exception as e: n["no text"] += 1; continue
    if old: n["text as on main" if t == old or old.startswith(b"#define") else "ANOTHER TEXT"] += 1
    for o, (v, w) in look(ck, raw, t).items():
        n[v] += 1
        if v == "HOLE": print(name, o, w[:300])
        if v == "NO": n[w[:70]] += 1
print(dict(n))
