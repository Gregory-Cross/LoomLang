"""Reviewer's shared parts. argv[1] = author's folder; env E3_TOOLS = folder of e3.py; env LOOM_EVAL = evaluator.
No code of the author is used. decide() uses all principal minors (Leibniz determinants);
valid() is the reviewer's own reading of the certificate rules; build() is the reviewer's own prover."""
import sys, os, json, itertools
from fractions import Fraction as Q
from math import lcm
sys.path.insert(0, os.environ['E3_TOOLS'])
from e3 import Prog, Case, NONE, decode, start, native, show
AUTHOR = sys.argv[1]
PROG = json.load(open(AUTHOR + '/PROGRAM.json'))
RAW = json.load(open(AUTHOR + '/reader/PD.json'))
DECL = [['zrow', 2], ['form', 3]]
lits = {s[1] for d in PROG['definitions'].values() for s in d['sites'].values() if s[0] == 'literal'}
POOL = {}
def _grab(k):
    if k in POOL: return
    x = RAW['pool'][k]; POOL[k] = x
    if type(x) is list:
        for y in (x[1] if x[0] == 'tuple' else [x[4]]): _grab(y)
for k in sorted(lits): _grab(k)
assert RAW['program'] == PROG
def machine(prog=PROG):
    P = Prog(prog['definitions'], prog['entry'])
    for k in POOL: P.L[k] = decode(POOL, k)
    return P
def z(a): return Case('zrow', 0, a) if a >= 0 else Case('zrow', 1, -a - 1)
def zv(x): return tuple(z(a) for a in x)
def zm(A): return tuple(zv(r) for r in A)
def isz(v): return type(v) is Case and v.c == 'zrow' and v.t in (0, 1) and type(v.v) is int
def iz(v): return v.v if v.t == 0 else -v.v - 1
def unpack(x):
    if type(x) is int: return x
    if type(x) is dict: return Case(x['case'][0], x['case'][1], unpack(x['case'][2]))
    return tuple(map(unpack, x))
def det(M):
    n = len(M)
    if n == 0: return 1
    if n > 4:                       # Bareiss, exact
        M = [list(r) for r in M]; s = 1; p = 1
        for k in range(n - 1):
            if M[k][k] == 0:
                r = next((i for i in range(k + 1, n) if M[i][k]), None)
                if r is None: return 0
                M[k], M[r] = M[r], M[k]; s = -s
            for i in range(k + 1, n):
                for j in range(k + 1, n): M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // p
            p = M[k][k]
        return s * M[-1][-1]
    t = 0
    for p in itertools.permutations(range(n)):
        v = (-1) ** sum(p[i] > p[j] for i in range(n) for j in range(i + 1, n))
        for i in range(n): v *= M[i][p[i]]
        t += v
    return t
def decide(A):
    """0 positive definite, 1 semidefinite and singular, 2 negative somewhere; by all principal minors."""
    n = len(A); lo = min(det([[A[i][j] for j in I] for i in I]) for k in range(n + 1) for I in itertools.combinations(range(n), k))
    return 0 if lo > 0 else 1 if lo == 0 else 2
def valid(v):
    """The class a correct checker may state for this input, or None (refuse)."""
    if type(v) is not tuple or len(v) != 4: return None
    n, A, m, c = v
    vec = lambda x: type(x) is tuple and len(x) == n and all(map(isz, x))
    mat = lambda M: type(M) is tuple and len(M) == n and all(map(vec, M))
    if type(n) is not int or type(m) is not int or m > 2 or not mat(A): return None
    A = [[iz(a) for a in r] for r in A]; R = range(n)
    if any(A[i][j] != A[j][i] for i in R for j in R): return None
    if m == 2:
        if not vec(c): return None
        x = [iz(a) for a in c]
        return 2 if sum(A[i][j] * x[i] * x[j] for i in R for j in R) < 0 else None
    if type(c) is not tuple or len(c) != 5: return None
    h, k, T, w, x = c
    if type(h) is not int or type(k) is not int or h < 1 or k < 1 or not mat(T) or not vec(w): return None
    T = [[iz(a) for a in r] for r in T]; w = [iz(a) for a in w]
    if any(T[i][j] != (h if i == j else 0) for i in R for j in R if j >= i): return None
    if any(a < 0 or (a == 0 and m == 0) for a in w): return None
    if any(sum(T[i][l] * w[l] * T[j][l] for l in R) != h * h * k * A[i][j] for i in R for j in R): return None
    if m == 0: return 0 if x == () else None
    if not vec(x) or not any(iz(a) for a in x): return None
    x = [iz(a) for a in x]
    return 1 if all(sum(A[i][j] * x[j] for j in R) == 0 for i in R) else None
def clear(x):
    d = lcm(1, *[Q(a).denominator for a in x]); return d, [int(a * d) for a in x]
def build(A):
    """Own prover: eliminate column by column on the whole matrix, keeping the congruence S = M A M^T."""
    n = len(A); S = [[Q(a) for a in r] for r in A]; M = [[Q(i == j) for j in range(n)] for i in range(n)]
    neg = lambda x: (n, zm(A), 2, zv(clear(x)[1]))
    for p in range(n):
        if S[p][p] < 0: return neg(M[p])
        if S[p][p] == 0:
            q = next((q for q in range(p + 1, n) if S[p][q]), None)
            if q is not None:       # x = M_q + t M_p, q-value S_qq + 2 t S_pq
                t = -(abs(S[q][q]) + 1) / S[p][q]
                return neg([M[q][i] + t * M[p][i] for i in range(n)])
            continue
        for r in range(p + 1, n):
            f = S[r][p] / S[p][p]
            for c in range(n): S[r][c] -= f * S[p][c]
            for c in range(n): S[c][r] -= f * S[c][p]
            for c in range(n): M[r][c] -= f * M[p][c]
    d = [S[i][i] for i in range(n)]
    L = [[Q(i == j) for j in range(n)] for i in range(n)]     # inverse of M (unit lower triangle)
    for i in range(n):
        for j in range(i): L[i][j] = -sum(M[i][k] * L[k][j] for k in range(j, i))
    h = lcm(1, *[a.denominator for r in L for a in r]); k = lcm(1, *[a.denominator for a in d])
    T = [[int(a * h) for a in r] for r in L]; w = [int(a * k) for a in d]
    zero = [i for i in range(n) if w[i] == 0]
    x = zv(clear(M[zero[0]])[1]) if zero else ()
    return (n, zm(A), 1 if zero else 0, (h, k, zm(T), zv(w), x))
def answer(r):
    """0/1/2 for a stated class, None for anything else."""
    if r[0] == 'result' and type(r[1]) is Case and r[1].c == 'form': return r[1].t if r[1].v == () else 'odd'
    return None
def matrix(v): return [[iz(a) for a in r] for r in v[1]]
def text(v):
    if isz(v): return str(iz(v)) + 'z'
    if type(v) is tuple: return '(' + ','.join(map(text, v)) + ')'
    return str(v) if type(v) is int else show(v)
