"""Values of every kind, right inputs damaged at one or two places. A yes must mean that the value has the right form and that its claim is true."""
import random, sys, itertools
from progs import *; import questionsB, author, sat
which, seed, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed)
isn = lambda v: isinstance(v, int); ist = lambda v: isinstance(v, tuple) and not (len(v) == 4 and v[0] == "case")
JUNK = [(), 0, 1, 2, 3, 5, (0,), (1, 1), ("case", "option", 1, 0), ("case", "truth", 1, ()), ("case", "order", 1, ()), (0, 0), (0, 0, 7), 2**70]
def damage(v):
    if ist(v) and v and R.random() < .85:
        i = R.randrange(len(v)); c = R.random()
        if c < .7: return v[:i] + (damage(v[i]),) + v[i + 1:]
        if c < .8: return v[:i] + v[i + 1:]
        if c < .9: return v[:i] + (v[i],) + v[i:]
        j = R.randrange(len(v)); w = list(v); w[i], w[j] = w[j], w[i]; return tuple(w)
    return R.choice([*JUNK, v + 1, max(v - 1, 0)] if isn(v) else JUNK)
def unsat(cl):   # clauses as sets of (variable, wanted)
    vs = sorted({v for c in cl for v, _ in c}); return not any(all(any(a[v] == w for v, w in c) for c in cl) for a in (dict(zip(vs, t)) for t in itertools.product((0, 1), repeat=len(vs))))
bits = lambda n: [i for i in range(n.bit_length()) if n >> i & 1]
def good_here_A(v):
    if not (ist(v) and len(v) == 2 and isn(v[0]) and ist(v[1]) and v[0] <= len(v[1])): return False
    F = v[1][:v[0]]; return all(ist(c) and len(c) == 2 and isn(c[0]) and isn(c[1]) for c in F) and unsat([{(i, 1) for i in bits(c[0])} | {(i, 0) for i in bits(c[1])} for c in F])
def good_author_A(v):
    if not (ist(v) and len(v) == 4 and isn(v[0]) and isn(v[1]) and ist(v[2]) and ist(v[3]) and v[1] <= len(v[2])): return False
    return all(ist(c) and all(isn(l) and l < 2 * v[0] for l in c) for c in v[2]) and unsat([{(l // 2, 1 - l % 2) for l in c} for c in v[2][:v[1]]])
def P_here(p): return [(u[0] - u[1], list(u[2])) for u in p] if ist(p) and all(ist(u) and len(u) == 3 and isn(u[0]) and isn(u[1]) and ist(u[2]) and all(map(isn, u[2])) for u in p) else None
def good_here_B(v):
    if not (ist(v) and len(v) == 4 and isn(v[0]) and isn(v[1]) and ist(v[3])): return False
    if not all(ist(r) and len(r) == 3 and isn(r[0]) and r[1] == 0 and P_here(r[2]) is not None for r in v[3]): return False
    return P_here(v[2]) is not None and questionsB.check(P_here(v[2]), [(r[0], P_here(r[2])) for r in v[3]])
def P_auth(p, n): return [(u[1][0] - u[1][1], list(u[0])) for u in p] if ist(p) and all(ist(u) and len(u) == 2 and ist(u[0]) and len(u[0]) == n and all(map(isn, u[0])) and ist(u[1]) and len(u[1]) == 2 and all(map(isn, u[1])) for u in p) else None
def good_author_B(v):
    if not (ist(v) and len(v) == 5 and isn(v[0]) and v[0] <= 6 and isn(v[1]) and v[1] and ist(v[3])): return False
    W = [(r[0], P_auth(r[1], v[0])) if ist(r) and len(r) == 2 and isn(r[0]) else (0, None) for r in v[3]]; p = P_auth(v[2], v[0])
    return p is not None and all(q is not None for _, q in W) and questionsB.check(p, W)
F = [[1, 2], [-1, 2], [1, -2], [-1, -2]]; st = [([2], [0, 1]), ([], [4, 2, 3])]; F2 = [[1], [-1, 3], [-3, 2], [-2]]; st2 = [([3], [0, 1]), ([], [4, 2, 3])]; F3 = [[1, 3], []]; st3 = [([], [1])]
x, y = questionsB.X[:2]; cut = questionsB.cut
pB = [(cut(2*x**2+2*y**2, 2), [(1, cut(x+y, 2)), (1, cut(x-y, 2))]), (cut(4*x**2+4*x+4, 1), [(1, cut(2*x+1, 1)), (3, cut(questionsB.lift(1), 1))]), ([], []), ([(5, [])], [(5, [(1, [])])])]
t, base, good = {"hereA": (refute, [refutation(F, st), refutation(F2, st2), refutation(F3, st3)], good_here_A), "authorA": (author.refA, [author.inA(F, st), author.inA(F2, st2), author.inA(F3, st3)], good_author_A),
    "hereB": (sos, [squares(*q) for q in pB], good_here_B), "authorB": (author.sosB, [author.inB(p, W, k) for (p, W), k in zip(pB, (2, 1, 0, 0))], good_author_B)}[which]
seen = set()
while len(seen) < N:
    v = damage(R.choice(base)); v = damage(v) if R.random() < .4 else v; seen.add(v)
seen = sorted(seen, key=repr); out = runs([(t, v) for v in seen]); c = {}
for v, r in zip(seen, out):
    y_ = r["end"] in (1, "truth.1(⟨⟩)"); g = good(v); k = ("yes" if y_ else r["end"] if r["end"] in ("CAP", "REFUSED", "BROKEN") else "failure or stop" if isinstance(r["end"], tuple) else "no", "true claim of the right form" if g else "not so"); c[k] = c.get(k, 0) + 1
    if y_ and not g: print("FALSE YES", v)
    if k[0] in ("REFUSED", "BROKEN", "failure or stop"): print(k[0], str(r.get("why", r["end"]))[:200], v) if c[k] < 3 else None
print(which, len(seen), c)
