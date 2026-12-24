import json, sys, random
from loomkit import start, run
from b import adapt
EV = "./loom-linux/evaluator"
O = json.load(open("./w/examples/10-pell-least-solution/program.json")); B = json.load(open(sys.argv[1]))
BIG = (109, 158070671986249, 15140424455100, 0, 10, ((10,9,2),(8,5,3),(7,12,1),(5,7,2),(9,4,4),(7,15,1),(8,3,6),(10,3,6),(8,15,1),(7,4,4),(9,7,2),(5,12,1),(7,5,3),(8,9,2),(10,1,20)))
I1 = adapt(json.load(open("./w/examples/10-pell-least-solution/input-1.json")))
I2 = adapt(json.load(open("./w/examples/10-pell-least-solution/input-2.json")))
def g(doc, v): return run(EV, start(doc, v, "a3b-pair", W=10**7, C=10**7))
for name, v in (("input-1", I1), ("input-2", I2), ("big", BIG)):
    o, b = g(O, v), g(B, v); print(name, "orig", o, "\n   rival", b, flush=True); assert o["answer"] == b["answer"]
if len(sys.argv) > 2:
    from math import isqrt
    def cf(d):
        a0 = isqrt(d); m, q, a = 0, 1, a0; rows = []
        while True:
            m = a*q - m; q = (d - m*m)//q; a = (a0 + m)//q; rows.append((m, q, a))
            if q == 1: return a0, rows
    def sol(d, a0, rows):
        p2, p1, q2, q1 = 0, 1, 1, 0
        for a in [a0] + [r[2] for r in rows[:-1]]: p2, p1, q2, q1 = p1, a*p1 + p2, q1, a*q1 + q2
        return (p1, q1) if len(rows) % 2 == 0 else (2*p1*p1 + 1, 2*p1*q1)
    r = random.Random(int(sys.argv[2])); n = bad = 0; kinds = {}
    for t in range(int(sys.argv[3])):
        d = r.randint(2, 120)
        while isqrt(d)**2 == d: d = r.randint(2, 120)
        a0, rows = cf(d); x, y = sol(d, a0, rows); rows = [list(w) for w in rows]
        k = r.randrange(8)
        if k == 1: x += r.choice([-1, 1, 2]) if x > 1 else 1
        elif k == 2: y += r.choice([-1, 1])
        elif k == 3: i = r.randrange(len(rows)); rows[i][r.randrange(3)] += r.choice([-1, 1])
        elif k == 4: rows = rows[:-1] if len(rows) > 1 else rows + rows
        elif k == 5: rows = rows + rows; 
        elif k == 6: a0 += r.choice([-1, 1])
        elif k == 7: x, y = x*x + d*y*y, 2*x*y       # second solution
        x, y = max(x, 1), max(y, 1)
        v = (d, x, y, 0, max(a0, 0), tuple(map(tuple, rows)))
        o, b = g(O, v), g(B, v); n += 1; ok = o["answer"] == b["answer"]; bad += not ok
        kinds[(k, str(o["answer"]))] = kinds.get((k, str(o["answer"])), 0) + 1
        if not ok: print("DISAGREE", v, o, b)
    print("random", n, "disagree", bad, sorted(kinds.items()))
