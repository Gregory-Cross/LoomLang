"""What fits into a minute on the evaluator, without a limit on the record."""
import sys
from progs import *; import sat, questionsA as qa, questionsB as qb, random
def chain(n): return [[1]] + [[-i, i + 1] for i in range(1, n)] + [[-n]], [([i], [i - 2 if i == 2 else n + i - 2, i - 1]) for i in range(2, n + 1)]
def grow(n):      # the chain, one step for each implication: n steps with two numbers each, in clauses about n variables
    F = [[1]] + [[-i, i + 1] for i in range(1, n)] + [[-n]]; m = len(F); st = []; last = 0
    for i in range(1, n): st.append(([i + 1], [last, i])); last = m + len(st) - 1
    return F, st + [([], [last, n])]
def variance(n):
    X = [qb.Q({tuple(int(i == j) for j in range(n)): 1}) for i in range(n)]
    qb.N = n; s = X[0]
    for a in X[1:]: s = s + a
    p = n * X[0] ** 0 * 0 if False else None
    p = X[0] * X[0]
    for a in X[1:]: p = p + a * a
    p = n * p - s * s
    return p.terms(), [(1, (X[i] - X[j]).terms()) for i in range(n) for j in range(i)]
jobs = [("A chain", n, (refute, refutation(*grow(n)))) for n in (100, 200, 400, 800)] + [("A pigeons", p, (refute, refutation(qa.pigeon(p, p - 1), sat.refute(qa.pigeon(p, p - 1))))) for p in (4, 5, 6)]
jobs += [("B variance", n, (sos, squares(*variance(n)))) for n in (4, 5, 6, 7, 8)] + [("B x^(2n)", n, (sos, squares([(1, [2 * n]), (-2, [n]), (1, [])], [(1, [(1, [n]), (-1, [])])]))) for n in (10, 100, 1000)]
for (k, n, j), r in zip(jobs, runs([(*j, 10**13, 10**12, 10**11, 100) for *_, j in jobs], 2)):
    v = j[1]; size = f"{len(v[1])} entries, {sum(max(0, len(c) - 2) for c in v[1])} numbers" if k[0] == "A" else f"{len(v[3])} squares, 2^{v[1]}, base {2*v[0]-1}"
    print(k, n, "|", size, "|", r)
