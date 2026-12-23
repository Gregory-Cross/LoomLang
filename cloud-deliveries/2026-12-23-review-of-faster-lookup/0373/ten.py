"""Ten comparisons (and a few beside them), old program on the BASE evaluator against new program on the draft built from source."""
import sys, time
from common0373 import *; import certs as c
x4 = [3, 0, 0, 0, 1]
T = [("1 pell", "pell", None, c.pell(277, 0)), ("2 pell negative", "pell", None, c.pell(421, 1)), ("2b pell none, even period", "pell", None, c.pell(463, 2)),
 ("3 snf 3x3", "snf", None, c.snf(37, 3, 3)), ("3b snf 2x4", "snf", None, c.snf(5, 2, 4, 9, 5, 6)), ("4 obstruction 3x2", "ob", None, c.ob(11, 3, 2, 35)), ("4b obstruction 2x3 wide", "ob", None, c.ob(3, 2, 3, 2**61 - 1)),
 ("5 poly factor", "poly", None, c.factor([12, -7, 5, 1], [-31, 4, 1])), ("6 poly eisenstein p=7", "poly", None, c.eisen([21, 14, -35, 0, 7, 1], 7, 0)),
 ("7 poly irreducible mod 2 and 3", "poly", None, c.modrows([1, 6, 1, 0, 0, 1], [(2, [[1, 0, 1, 0, 0, 1]])])),
 ("8 prime 7919", "prime", None, c.prime(7919)), ("8b prime 1000003", "prime", None, c.prime(1000003)), ("8c composite 8633=89*97", "prime", None, c.composite(8633, 89, 97)),
 ("9 library mul 2^90+7 by -(2^75+1)", "library", "mul", (c.z(2**90 + 7), c.z(-2**75 - 1))), ("9b library div -10^30+1 by 10^9+7", "library", "div", (c.z(-10**30 + 1), c.z(10**9 + 7))),
 ("9c library div 5 by 10^30", "library", "div", (c.z(5), c.z(10**30))), ("10 library solve 2x2", "library", "frac_solve", tuple(c.fr(*q) for q in ((3, 7), (-5, 11), (13, 4), (2, 9), (1, 6), (-8, 3)))),
 ("10b library harmonic 12", "library", "frac_harmeach", (12,)), ("10c library add of signed", "library", "add", (c.z(-41), c.z(977)))]
if __name__ == "__main__":
    print("%-36s %-22s %9s %8s %7s | %8s %7s %6s | %s" % ("case", "answer", "old W", "C", "steps", "new W", "C", "steps", "W saved"))
    for name, f, op, v in T:
        t = time.time(); a, b = pair(f, v, op); same = (a["kind"], a["value"]) == (b["kind"], b["value"])
        print("%-36s %-22s %9s %8s %7s | %8s %7s %6s | %5.1f%% %s" % (name, str(a["value"])[:22], a["W"], a["C"], a["n"], b["W"], b["C"], b["n"], 100 - 100 * b["W"] / a["W"], "same" if same else "DIFFERENT " + str(b)), flush=True)
