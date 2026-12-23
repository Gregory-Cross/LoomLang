"""objects.py: own constructions and own checkers, no code of the contributor.
Each checker reads the whole object and decides the mathematical statement directly (breadth-first search, painting, integer dot products)."""
import itertools, random
nat = lambda x: type(x) is int and x >= 0
def moore(A, n, d):
    """simple d-regular graph on n vertices, girth exactly 5, diameter exactly 2 (decided by search, not by common neighbours)"""
    if type(A) is not tuple or len(A) != n or any(type(r) is not tuple or len(r) != n or any(not nat(x) or x > 1 for x in r) for r in A): return False
    if any(A[i][i] or A[i][j] != A[j][i] for i in range(n) for j in range(n)): return False
    N = [[j for j in range(n) if A[i][j]] for i in range(n)]
    if any(len(x) != d for x in N): return False
    girth, diam = 99, 0
    for s in range(n):
        D = {s: 0}; P = {s: None}; Q = [s]
        for u in Q:
            for v in N[u]:
                if v not in D: D[v] = D[u]+1; P[v] = u; Q.append(v)
                elif P[u] != v: girth = min(girth, D[u]+D[v]+1)
        if len(D) < n: return False
        diam = max(diam, max(D.values()))
    return (girth, diam) == (5, 2)
def square(R, n, L):
    """n axis-parallel squares, pairwise different positive integer sides, tiling [0,L]^2 (decided by painting cells between the cut lines)"""
    if type(R) is not tuple or len(R) != n or any(type(r) is not tuple or len(r) != 3 or not all(map(nat, r)) for r in R): return False
    if any(s == 0 or x+s > L or y+s > L for x, y, s in R) or len({r[2] for r in R}) != n: return False
    X = sorted({0, L} | {v for x, y, s in R for v in (x, x+s)}); Y = sorted({0, L} | {v for x, y, s in R for v in (y, y+s)})
    ix = {v: i for i, v in enumerate(X)}; iy = {v: i for i, v in enumerate(Y)}
    C = [[0]*(len(Y)-1) for _ in range(len(X)-1)]
    for x, y, s in R:
        for i in range(ix[x], ix[x+s]):
            for j in range(iy[y], iy[y+s]): C[i][j] += 1
    return all(c == 1 for r in C for c in r)
def hadamard(H, n):
    """bits 0,1 read as +1,-1; H H^T = n I by integer dot products"""
    if type(H) is not tuple or len(H) != n or any(type(r) is not tuple or len(r) != n or any(not nat(x) or x > 1 for x in r) for r in H): return False
    M = [[1-2*x for x in r] for r in H]
    return all(sum(a*b for a, b in zip(M[i], M[j])) == (n if i == j else 0) for i in range(n) for j in range(n))
def rectangles(R):
    """proper sub-rectangles (more than one, fewer than all) that are tiled by some of the squares: [] iff simple"""
    out = []; xs = sorted({r[0] for r in R}); ys = sorted({r[1] for r in R}); X = sorted({r[0]+r[2] for r in R}); Y = sorted({r[1]+r[2] for r in R})
    corner = {(r[0], r[1]) for r in R}; full = max(X)
    for x0, y0 in corner:
        for x1 in X:
            for y1 in Y:
                if x1 <= x0 or y1 <= y0: continue
                k = [r for r in R if r[0] >= x0 and r[1] >= y0 and r[0]+r[2] <= x1 and r[1]+r[2] <= y1]
                if 1 < len(k) < len(R) and sum(r[2]**2 for r in k) == (x1-x0)*(y1-y0): out.append((x0, y0, x1, y1, len(k)))
    return out
mat = lambda n, f: tuple(tuple(int(bool(f(i, j))) for j in range(n)) for i in range(n))
def petersen():  # generalised Petersen graph P(5,2): outer 5-cycle, inner pentagram, spokes
    E = {(i, (i+1) % 5) for i in range(5)} | {(5+i, 5+(i+2) % 5) for i in range(5)} | {(i, i+5) for i in range(5)}
    return mat(10, lambda i, j: (i, j) in E or (j, i) in E)
def hoffman():  # 35 triples of a 7-set and one orbit of 15 of the 30 Fano planes: triples joined if disjoint, plane joined to its 7 lines
    T = [frozenset(t) for t in itertools.combinations(range(7), 3)]
    F = frozenset(frozenset((a, (a+1) % 7, (a+3) % 7)) for a in range(7)); orb = {F}; todo = [F]
    gens = [[1, 2, 0, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6, 0]]  # a 3-cycle and a 7-cycle, both even: they generate the alternating group
    while todo:
        P = todo.pop()
        for g in gens:
            Q = frozenset(frozenset(g[x] for x in l) for l in P)
            if Q not in orb: orb.add(Q); todo.append(Q)
    assert len(orb) == 15
    V = T+sorted(orb, key=lambda P: sorted(map(sorted, P)))
    def e(a, b):
        if a < 35 and b < 35: return not V[a] & V[b]
        if a < 35 <= b: return V[a] in V[b]
        return b < 35 and V[b] in V[a]
    return mat(50, e)
def sylvester(k): return mat(2**k, lambda i, j: bin(i & j).count('1') % 2)
def paley(q):  # order q+1, q = 3 mod 4 prime
    S = {x*x % q for x in range(1, q)}
    return tuple(tuple(0 if i == 0 or j == 0 else 1 if i == j else int((j-i) % q not in S) for j in range(q+1)) for i in range(q+1))
def tiling():  # own drop of the 21 sides: always into the lowest, then leftmost gap
    side = [50, 35, 27, 8, 19, 15, 17, 11, 6, 24, 29, 25, 9, 2, 7, 18, 16, 42, 4, 37, 33]; sky = {0: 0, 112: None}; R = []
    for s in side:
        xs = sorted(sky); x = min(xs[:-1], key=lambda v: (sky[v], v)); y = sky[x]; e = xs[xs.index(x)+1]; assert x+s <= e
        R.append((x, y, s)); sky[x] = y+s
        if x+s < e: sky[x+s] = y
        xs = sorted(sky)
        for a, b in zip(xs, xs[1:]):
            if sky[b] == sky[a]: del sky[b]; sky[b] = None
        sky = {k: v for k, v in sky.items() if v is not None or k == 112}
    return tuple(R)
def relabel(A, p, q=None): q = q or p; return tuple(tuple(A[i][j] for j in q) for i in p)
