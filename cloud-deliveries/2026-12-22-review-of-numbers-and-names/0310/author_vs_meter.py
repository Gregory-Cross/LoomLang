"""Prices every one of the author's frozen predictions with the reviewer's own meter and compares W, C, events, result.
Run: python3 -B author_vs_meter.py PROGRAM.json PREDICTIONS-01.jsonl PREDICTIONS-02.jsonl [FAULT]"""
import sys, json
from e3model import *
OPS = "fromint read neg add sub mul cmp inv div gcd harmeach harmfinal checkadd checkmul solve".split()
def dec(e):
    if isinstance(e, int): return e
    if e[0] == "tuple": return tuple(dec(x) for x in e[1:])
    return Case(e[1], e[2], dec(e[3]) if len(e) > 3 else ())
if __name__ == "__main__":
    t = json.load(open(sys.argv[1])); pool = literal_pool(t)
    fault = sys.argv[4] if len(sys.argv) > 4 else None
    rows = [json.loads(l) for f in sys.argv[2:4] for l in open(f)]
    bad = 0; byop = {}
    for r in rows:
        v = Case("qcmd", OPS.index(r["op"]), dec(r["payload"]))
        m = Meter(t["program"], fault); res = show(m.run("main", v, pool))
        ok = (m.W, m.C, m.E, res) == (r["W"], r["C"], r["E"], str(r["shown"]))
        byop.setdefault(r["op"], [0, 0])[0 if ok else 1] += 1
        if not ok:
            bad += 1
            if bad <= 5: print("DIFF", r["key"], (m.W, m.C, m.E, res), (r["W"], r["C"], r["E"], r["shown"]))
    print("rows %d agree %d differ %d" % (len(rows), len(rows) - bad, bad)); print(byop)
