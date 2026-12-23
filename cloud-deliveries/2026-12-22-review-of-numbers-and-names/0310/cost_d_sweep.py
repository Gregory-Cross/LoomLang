"""Question d sweep: for each op, family and width, SAMPLES random instances priced by the reviewer's meter (no evaluator);
counts where the g-checker (full validation, same boundary as q_add/q_mul) is cheaper than the calculator on W, on C, on both,
and the same for the author's checker and for the cores (no operand validation on either side).
Run: python3 -B cost_d_sweep.py PROGRAM.json BITS[,BITS...] SAMPLES [FAMILIES]"""
import sys, json, random
from e3model import *
from calls10 import CTX
import checkers
from cost_d import family, claim, frc
if __name__ == "__main__":
    t = json.load(open(sys.argv[1])); prog, decl = checkers.build(t); pool = literal_pool(t)
    S = int(sys.argv[3]); r = random.Random(3100)
    FAMS = sys.argv[4].split(",") if len(sys.argv) > 4 else ("rand", "samed", "bigg", "fib")
    def pr(k, f):
        m = Meter(prog); res = m.run("rmain", Case("rcmd", k, tuple(f)), pool); return m.W, m.C, show(res)
    print("op fam bits: wins of g-checker over calculator W/C/both | author checker W/C/both | g-core over calc-core W/C/both | median ratio gW/calcW, gC/calcC")
    for n in map(int, sys.argv[2].split(",")):
        for op in ("add", "mul"):
            for fam in FAMS:
                cnt = [0] * 9; ratios = []
                for s in range(S if fam != "fib" else 1):
                    x, y = family(fam, n, r); c, g, u, v = claim(op, x, y); a, b = frc(x), frc(y)
                    K = {"add": [0, 1, 2, 4, 5], "mul": [7, 8, 9, 10, 11]}[op]
                    calc = pr(K[0], [a, b]); au = pr(K[1], [a, b, c, u, v]); gc = pr(K[2], [a, b, c, g, u, v])
                    cc = pr(K[3], [a, b]); gcore = pr(K[4], [a, b, c, g, u, v])
                    assert au[2] == gc[2] == gcore[2] == "1" and calc[2].endswith(show(c) + ")") and cc[2] == show(c), (au, gc, calc)
                    for i, (p, q) in enumerate(((gc, calc), (au, calc), (gcore, cc))):
                        cnt[3 * i] += p[0] < q[0]; cnt[3 * i + 1] += p[1] < q[1]; cnt[3 * i + 2] += p[0] < q[0] and p[1] < q[1]
                    ratios.append((gc[0] / calc[0], gc[1] / calc[1]))
                ratios.sort(); mr = ratios[len(ratios) // 2]
                print("%s %s %d (n=%d): %d/%d/%d | %d/%d/%d | %d/%d/%d | %.3f %.3f" % (op, fam, n, len(ratios), *cnt, *mr), flush=True)
