"""Random operands split by common factor: quotient checker q_cq*_m against the calculator with the same product helper (meter).
Run: python3 -B split_g.py PROGRAM.json BITS SAMPLES"""
import sys, random
from cost_d3 import *
t, prog, decl, pool = setup(); r = random.Random(41)
for op in ("add", "mul"):
    for n in map(int, sys.argv[2].split(",")):
        rows = {"g=1": [], "g>1": []}
        for _ in range(int(sys.argv[3])):
            x, y = family("rand", n, r); A = args(op, x, y); p = run(prog, pool, nm(op, "cq", "_m"), A["cq"]); q = run(prog, pool, nm(op, "calc", "_m"), A["calc"])
            rows["g=1" if A["cg"][3] == 1 else "g>1"].append((p[0] / q[0], p[1] / q[1]))
        for k, v in rows.items():
            if v: print(op, n, k, "n=%d" % len(v), "W wins %d, C wins %d, both %d;" % (sum(a < 1 for a, b in v), sum(b < 1 for a, b in v), sum(a < 1 and b < 1 for a, b in v)), "W ratio %.2f..%.2f C ratio %.2f..%.2f" % (min(v)[0], max(v)[0], min(b for a, b in v), max(b for a, b in v)), flush=True)
