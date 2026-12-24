"""startcheck.py FILE: one start, both observers, image against evaluator."""
import sys, rc
from progs import judge
raw = open(sys.argv[1], "rb").read().rstrip(b"\n"); image, _ = rc.build(raw, "production")
for o in ("ordinary", "linked-exact"): r = judge(image, raw, o); print(o, r[0], r[1])
