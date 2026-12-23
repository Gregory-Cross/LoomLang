"""Question e: harmonic sizes that the author capped or skipped, and the two linear systems, on the evaluator with streamed stdout.
Run: python3 -B harm_e.py PROGRAM.json REF [SIZES]   (SIZES default 24,28,32,40; both arms each). Compares with Fraction and the reviewer's meter."""
import sys, json, time
from fractions import Fraction as F
from e3model import *
from calls10 import CTX, fr, cmd
from rand_diff import canon, ok
if __name__ == "__main__":
    t = json.load(open(sys.argv[1])); t["context"] = CTX; pool = literal_pool(t)
    sizes = list(map(int, sys.argv[3].split(","))) if len(sys.argv) > 3 else [24, 28, 32, 40]
    jobs = [("harmeach %d" % n, cmd(10, n), show(ok(canon(sum((F(1, k) for k in range(1, n + 1)), F(0)))))) for n in sizes]
    jobs += [("harmfinal %d" % n, cmd(11, n), show(ok(canon(sum((F(1, k) for k in range(1, n + 1)), F(0)))))) for n in sizes]
    jobs += [("solve 2x+3y=1,5x-y=2", cmd(14, (fr(2, 1), fr(3, 1), fr(5, 1), fr(-1, 1), fr(1, 1), fr(2, 1))), show(ok((canon(F(7, 17)), canon(F(1, 17)), 1)))),
             ("solve x+y/2=1/3,x/2+y/3=1/4", cmd(14, (fr(1, 1), fr(1, 2), fr(1, 2), fr(1, 3), fr(1, 3), fr(1, 4))), show(ok((canon(F(-1, 6)), canon(F(1)), 1))))]
    for name, v, want in jobs:
        m = Meter(t["program"]); mres = show(m.run("main", v, pool))
        t0 = time.time(); rc, res, pair, n, e = run_ref(sys.argv[2], doc(t, v, name.replace(" ", "-")))
        print("%-30s ref exit %d W,C %s events %s %.0fs | meter %d,%d,%d | value %s | %s" % (name, rc, pair, n, time.time() - t0, m.W, m.C, m.E,
              "Fraction-agree" if str(res) == want else "DIFFER %s" % res, "price-agree" if pair == [m.W, m.C] and n == m.E else "PRICE-DIFFER"), flush=True)
