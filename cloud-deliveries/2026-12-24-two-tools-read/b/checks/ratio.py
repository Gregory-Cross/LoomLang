"""ratio.py HERE A : the shortest line and the most steps for each line of a run, over the texts in bases/ and holes/yes-* and drawn starts"""
import sys; sys.path.insert(0, sys.argv[1])
from look import *
import random_starts
A = Path(sys.argv[2]); ck = load(A / "checker.py"); best = (0,); short = (10**9,); n = 0
S = [(c.name, c.read_bytes(), json.loads(c.with_suffix(".json").read_bytes())) for c in [*(A / "bases").glob("*.c"), *(A / "holes").glob("yes-*.c")]]
for s in range(20000, 20700):
    d = random_starts.make(s, ["add", "sub", "compare"], "a3b-pair")
    try: S.append((d["start"], lab.text(a1_emit.written(d)), d))
    except Exception: pass
for name, t, d in S:
    try: m = ck.read_text(t, d); ck.check_caps(m, d); M = ck.Machine(m, d, 400000); e = M.run(); r = M.printer.render("ordinary", e[0], e[1]).splitlines(True)
    except Exception: continue
    n += 1; best = max(best, (e[2] / len(r), e[2], len(r), name)); short = min(short, (min(map(len, r[:-1])), name)) if len(r) > 1 else short
print(n, "runs; most steps for a line", best, "; shortest private line", short)
