"""compare_plans.py HAND ANSWERS K... : the hand-made plans beside the emitter's, each leaf counted; prints every difference."""
import json, sys
from pathlib import Path
def leaves(x, y, at=""):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted({*x, *y}): yield from leaves(x.get(k, "absent"), y.get(k, "absent"), f"{at}/{k}")
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y) and x:
        for i, (a, b) in enumerate(zip(x, y)): yield from leaves(a, b, f"{at}/{i}")
    else: yield at, x, y
for k in map(int, sys.argv[3:]):
    a, b = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (f"{sys.argv[1]}/plan-{k}.json", f"{sys.argv[2]}/answers-{k}.json"))
    all_ = list(leaves(a, b)); bad = [l for l in all_ if l[1] != l[2]]
    print(f"program {k}: {len(all_)} answers, {len(bad)} differ")
    for at, x, y in bad: print("  ", at, "hand", json.dumps(x), "emitter", json.dumps(y))
