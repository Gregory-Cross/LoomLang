"""Faults planted in the two programs. The wrong evidence below must get past the faulty program, and not past the right one."""
import progs, questionsB as qb
from progs import *
src = open(progs.__file__).read(); x, y = qb.X[:2]; cut = qb.cut
def faulty(a, b):
    assert src.count(a) == 1, (src.count(a), a); ns = {"__name__": "faulty"}; exec(compile(src.replace(a, b), "faulty", "exec"), ns); return ns
G = [[1, 2], [-1, 2], [1, -2]]                      # x = y = true is a solution
tiny = (1, 1, poly([(3, []), ]), ((1, 0, poly([(1, [])])),)); cases = [
 ("23: a step may lean on itself", 'lt("i", "k", let("d"', 'lt("i", add("k", 1), let("d"', "refute", refutation(G, [([], [3])])),
 ("23: a clause with two literals left will do", 'def one(r, y): return eq(P("and", r, sub(r, 1)), 0, y, NO)', 'def one(r, y): return eq(r, r, y, NO)', "refute", refutation([[1, 2], [-1, -2]], [([], [0, 1])])),
 ("24: the weight below 0 isn't looked at", 'eq(get("r", 1), 0,', 'eq(get("r", 1), get("r", 1),', "sos", squares(cut((x - 1)**2, 1), [(1, cut(x - 1, 1)), (0, cut(qb.lift(1), 1)), ])[:3] + (((1, 0, poly(cut(x - 1, 1))), (0, 1, poly(cut(qb.lift(1), 1)))),)),
 ("24: the size of the coefficients isn't checked: x = 2 at the point 2", 'eq(P("shr", "C", "s"), 0,', 'eq("s", "s",', "sos", (1 + 1, 1, poly([(1, [1])]), ((2, 0, poly([(1, [0])])),))),
 ("24: exponents may be too large: xy = x·x³ in base 3", 'lt("d", "b", call', 'lt(0, add("b", 1), call', "sos", None)]
# exponents (0,1) and (3,0) are the same place in base 3 (h = 2)
cases[-1] = cases[-1][:4] + ((2, 9, poly([(1, [0, 2])]), ((1, 0, poly([(1, [3, 0])])),)),)
for t, a, b, which, v in cases:
    bad = run(faulty(a, b)[which], v)["end"]; good = run(getattr(progs, which), v)["end"]; print("noticed" if bad == 1 and good != 1 else "NOT NOTICED", "|", t, "| faulty says", bad, "| right says", good)
