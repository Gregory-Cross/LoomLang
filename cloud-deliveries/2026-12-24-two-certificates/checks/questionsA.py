from itertools import combinations, product
from sat import *
def colour(n, edges, k):
    v = lambda i, c: i * k + c + 1
    return [[v(i, c) for c in range(k)] for i in range(n)] + [[-v(i, c), -v(j, c)] for i, j in edges for c in range(k)]
def one_each(rows): return [list(r) for r in rows] + [[-a, -b] for r in rows for a, b in combinations(r, 2)]
def pigeon(p, h): return [[i * h + j + 1 for j in range(h)] for i in range(p)] + [[-(i * h + j + 1), -(k * h + j + 1)] for i, k in combinations(range(p), 2) for j in range(h)]
def ramsey(n):
    e = {x: i + 1 for i, x in enumerate(combinations(range(n), 2))}
    return [[s * e[x] for x in combinations(t, 2)] for t in combinations(range(n), 3) for s in (-1, 1)]
def sumfree(n): return [[s * x for x in sorted({a, b, a + b})] for a in range(1, n) for b in range(a, n) if a + b <= n for s in (-1, 1)]
def vdw(n, k=3): return [[s * (a + i * d) for i in range(k)] for d in range(1, n) for a in range(1, n + 1) if a + (k - 1) * d <= n for s in (-1, 1)]
def xor(vs, b): return [[v if x else -v for v, x in zip(vs, xs)] for xs in product((0, 1), repeat=len(vs)) if sum(1 - x for x in xs) % 2 != b]
def cycle(n): return [(i, (i + 1) % n) for i in range(n)]
def dominoes(cells):
    cells = set(cells); d = [(a, b) for a in sorted(cells) for b in ((a[0] + 1, a[1]), (a[0], a[1] + 1)) if b in cells]
    return one_each([[i + 1 for i, x in enumerate(d) if c in x] for c in sorted(cells)])
def queens(n, k):   # k rows of n have a queen each
    v = lambda r, c: r * n + c + 1
    return [[v(r, c) for c in range(n)] for r in range(k)] + [[-v(r, c), -v(q, d)] for r, q in combinations(range(k), 2) for c in range(n) for d in range(n) if c == d or abs(c - d) == q - r]
WHEEL = [(0, i) for i in range(1, 6)] + [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5)]
PETERSEN = cycle(5) + [(i, i + 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
EIGHT = [[1, 2, -3], [-1, -2, 3], [2, 3, -4], [-2, -3, 4], [-1, -3, -4], [1, 3, 4], [-1, 2, 4], [1, -2, -4]]
K4E = list(combinations(range(4), 2))
def tseitin(n, edges, odd): return [c for v in range(n) for c in xor([i + 1 for i, e in enumerate(edges) if v in e], int(v in odd))]
def latin(givens, n=3):
    v = lambda r, c, d: (r * n + c) * n + d + 1; R = range(n)
    return [[v(r, c, d) for d in R] for r in R for c in R] + [[-v(r, c, d), -v(r, k, d)] for r in R for c, k in combinations(R, 2) for d in R] + [[-v(r, c, d), -v(k, c, d)] for c in R for r, k in combinations(R, 2) for d in R] + [[v(*g)] for g in givens]
A = [("Nevada and its five neighbours in 3 colours", colour(6, WHEEL, 3)), ("six people, no 3 friends, no 3 strangers", ramsey(6)), ("4 pigeons in 3 holes", pigeon(4, 3)), ("3 pigeons in 2 holes", pigeon(3, 2)),
 ("1 to 5 in two sum-free halves", sumfree(5)), ("1 to 9 in two halves without 3 in arithmetic progression", vdw(9)), ("Belgium, France, Germany, Luxembourg in 3 colours", colour(4, K4E, 3)), ("a triangle in 2 colours", colour(3, cycle(3), 2)),
 ("a ring of 5 in 2 colours", colour(5, cycle(5), 2)), ("a ring of 7 in 2 colours", colour(7, cycle(7), 2)), ("Petersen's graph in 2 colours", colour(10, PETERSEN, 2)), ("dominoes on a 4 by 4 board without two opposite corners", dominoes([(i, j) for i in range(4) for j in range(4) if (i, j) not in ((0, 0), (3, 3))])),
 ("dominoes on 3 by 3", dominoes([(i, j) for i in range(3) for j in range(3)])), ("3 queens on 3 by 3", queens(3, 3)), ("2 queens on 2 by 2", queens(2, 2)), ("eight clauses that leave out all 16 cases of 4", EIGHT), ("all four clauses in 2", [[1, 2], [-1, 2], [1, -2], [-1, -2]]), ("x and not x", [[1], [-1]]),
 ("the empty clause is given", [[1, 2], []]), ("x+y=1, y+z=1, x+z=1 mod 2", xor([1, 2], 1) + xor([2, 3], 1) + xor([1, 3], 1)), ("odd degrees at one corner of K4", tseitin(4, K4E, {0})), ("odd at three corners of a prism's triangle", tseitin(3, cycle(3), {0, 1, 2})),
 ("a chain of 20 implications", [[1]] + [[-i, i + 1] for i in range(1, 20)] + [[-20]]), ("a circle of implications with x and not y", [[-1, 2], [-2, 3], [-3, 1], [1], [-2]]), ("a Latin square of 3 with 1 in two places of a row", latin([(0, 0, 0), (0, 1, 0)])), ("a Latin square of 3 with 012 / 0", latin([(0, 0, 0), (1, 1, 0), (2, 2, 1)])),
 ("a literal twice in a clause", [[1, 1], [-1, -1, -1]]), ("a clause with x and not x beside", [[1, -1, 2], [1, 2], [-1, 2], [-2]]), ("a liar puzzle: A says B lies, B says both speak the truth", [[1, 2], [-1, -2], [-2, 1], [-2, 2], [2, -1, -2], [2]]), ("variable 900 and its negation", [[900, 3], [-900], [-3]])]
if __name__ == "__main__":
    print(len(A))
    for name, f in A:
        s = refute(f); assert check(f, s) is None; print(len(f), len(s), sum(len(h) for _, h in s), name)
