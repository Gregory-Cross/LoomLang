"""Ten wrong pieces of evidence for each question, on both programs; an independent judge says first that they are wrong."""
from progs import *; import sat, questionsA, questionsB, author
yes = lambda r: r["end"] in (1, "truth.1(⟨⟩)")
F = [[1, 2], [-1, 2], [1, -2], [-1, -2]]; G = [[1, 2], [-1, 2], [1, -2]]   # G has the solution x = y = true
A = [("a hint left out", F, [([2], [0]), ([], [4, 2, 3])]), ("the last hint left out", F, [([2], [0, 1]), ([], [4, 2])]), ("hints in the wrong order", F, [([2], [0, 1]), ([], [2, 3, 4])]),
 ("a step that leans on itself", G, [([], [3])]), ("a step that leans on a later one", G, [([-2], [4, 0, 1]), ([], [3, 0, 1])]), ("no empty clause at the end", F, [([2], [0, 1]), ([-2], [2, 3])]), ("a formula with a solution", G, [([2], [0, 1]), ([], [3, 2])]),
 ("a number that no clause has", F, [([2], [0, 1]), ([], [4, 2, 99])]), ("the opposite of what follows", F, [([-2], [0, 1]), ([], [4, 0, 1])]), ("a step without evidence", F, [([2], []), ([], [4, 2, 3])]), ("no steps at all", F, [])]
x, y, z = questionsB.X[:3]; cut = questionsB.cut
B = [("a negative weight, sum right, claim false", 1, -x**2, [(-1, x)]), ("a negative weight, sum right, claim true", 1, x**2, [(2, x), (-1, x)]), ("one coefficient off by one", 2, x**2+y**2-x*y, [(1, x-y)]), ("a square missing", 3, 2*(x**2+y**2+z**2-x*y-y*z-z*x), [(1, x-y), (1, y-z)]),
 ("a mixed term forgotten", 2, x**2+y**2, [(1, x+y)]), ("a wrong weight", 1, 4*x**2+4*x+4, [(1, 2*x+1), (2, questionsB.lift(1))]), ("a sign wrong", 2, x**2+y**2-2*x*y, [(1, x+y)]), ("x for y", 2, x**2, [(1, y)]), ("no squares, not zero", 1, x**2, []), ("rounded numbers: 3x² from (17/10 x)², times 100", 1, 300*x**2, [(1, 17*x)]), ("decimals of a solver: a remainder of 1 in 10³⁰", 1, 10**30*x**2+1, [(10**30, x)])]
def aB(n, p, W):
    v = author.inB(p, [(max(w, 0), q) for w, q in W], n)      # the author's form has no negative weight: here as the pair for w, a value of the wrong kind
    return v[:3] + (tuple((w if w >= 0 else (0, -w), r[1]) for (w, _), r in zip(W, v[3])),) + v[4:]
assert all(sat.check(f, s) is not None for _, f, s in A)
b = [(n, cut(p, k), [(w, cut(questionsB.lift(q), k)) for w, q in W], k) for n, k, p, W in B]; assert not any(questionsB.check(p, W) for _, p, W, _ in b)
r = runs([(refute, refutation(f, s)) for _, f, s in A] + [(author.refA, author.inA(f, s)) for _, f, s in A] + [(sos, squares(p, W)) for _, p, W, _ in b] + [(author.sosB, aB(k, p, W)) for _, p, W, k in b])
i = 0
for t, k in (("A", len(A)), ("B", len(b))):
    for (n, *_), here, his in zip(A if t == "A" else b, r[i:i + k], r[i + k:i + 2 * k]): print(f"{t} {n:52} here {here['end']!s:12} author {his['end']}")
    i += 2 * k
print("false yes here and there:", sum(map(yes, r)), "of", len(r))
