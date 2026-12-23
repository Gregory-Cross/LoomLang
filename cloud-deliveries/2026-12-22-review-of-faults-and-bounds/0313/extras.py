"""Damaged nested values against an own strict reader, and an entry value which is no command.  extras.py PROGRAM.json REF"""
import sys, os
ARGS = sys.argv[1:]; sys.argv = ["x", ARGS[0], "-", "0", "0"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "attack.py")).read().split("\nbig(main)")[0]; exec(src)
def rn(v, d=3):
    if d == 0: return {(): rfr(v)}
    p = {}; last = -1
    for t in items(v):
        need(istup(t) and len(t) == 2 and isnat(t[0]) and t[0] > last); last = t[0]; q = rn(t[1], d - 1); need(q and all(q.values()))
        for e, c in q.items(): p[(last,) + e] = c
    return p
def go():
    M = Machine(prog); tab = Counter()
    for _ in range(6000):
        a, b = rp(4, 2), rp(4, 2); op = rnd.choice(["nestedadd", "nestedmul"]); v = damage((nenc(a), nenc(b)))
        try: need(istup(v) and len(v) == 2); p, q = rn(v[0]), rn(v[1]); w = Case("pout", 0, nenc(padd(p, q) if op == "nestedadd" else pmul(p, q)))
        except Bad: w = Case("pout", 1, ())
        g = attempt(M, op, v); tab[(op, w.j, "ok" if g == w else "WRONG")] += 1
    print("NESTED damaged:", dict(tab))
    d = document(prog, "ns", ()); d["pool"]["k"] = ["case", "zrow", 2, 0, "one"]; d["admissions"]["i"] = "k"
    rc, pj, _ = evaluator(ARGS[1], d); print("entry value zrow.0(1):", rc, pj["projection"])
big(go)
