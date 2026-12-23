"""The exact price of every accepted input, derived by hand from EDITION.md E3-b and the 24 definitions, definition by definition.
usage: check_price.py DELIVERY table | DELIVERY real I/N.  A price is a complex number W + C*1j while adding up."""
import sys, json, csv
from lib import *
B = bits; J = 1j
def cmp(a, b): u, v = B(a), B(b); return u + v + 4 + 4 * B(2 * (u + v + 2)) + (2 * u if u == v else 0) + 2 * J
def inc(a): u = B(a); m = max(u, 1); return u + 1 + 3 * (m + 1) + 4 * B(2 * (u + 3)) + B(a + 1) * J
def dec(a): u = B(a); return 2 * u + 1 + 2 * (u + 1) + 4 * B(2 * (u + 3)) + B(a - 1) * J          # a >= 1
def ln(j): return 1 + B(j) + B(j) * J
def loop(n, step, a=0): return sum(cmp(i, n) + inc(i) + step(i) for i in range(a, n)) + 3 + cmp(n, n)
def vector(v, n): return loop(len(v), lambda i: 17 + B(i) + cmp(v[i], n))
def prior(v, x, i, c): return 7 + cmp(0, 0) + sum(c + cmp(a, 0) + 2 * dec(a) + B(a - 1) + cmp(v[a - 1], x) for a in range(1, i + 1))
def distinct(v): return loop(len(v), lambda i: 14 + B(i) + prior(v, v[i], i, 22))
def rows(T): n = len(T); return loop(n, lambda i: 22 + B(i) + ln(n) + cmp(n, n) + vector(T[i], n))
def ids(T, M): return loop(len(T), lambda i: 60 + 3 * B(i) + 2 + 2 * cmp(i, i) + 2 * (B(i) + B(M[i]) + cmp(0, 0)))
def assoc(T, g):
    n = len(T); X = range(n) if g is None else g; r = 0; ends = 3 + cmp(len(X), len(X))
    for i in range(n):
        for j in range(n):
            ij = T[i][j]; r += ends
            for t, x in enumerate(X):
                jx = T[j][x]; v = T[ij][x]
                r += cmp(t, len(X)) + inc(t) + 2 * (B(i) + B(j) + B(x)) + B(ij) + B(jx) + cmp(v, v) + (49 + cmp(0, 0) if g is None else 52 + B(t) + cmp(1, 0))
    return r + n * loop(n, lambda j: 20) + loop(n, lambda i: 18)
def words(T, g, w):
    n, k = len(T), len(g); el = [r[0] for r in w]
    def row(i):
        x, p, q = w[i]
        return 83 + B(i) + 2 * J + cmp(3, 3) + cmp(x, n) + cmp(p, i) + cmp(q, k) + prior(el, x, i, 26) + B(p) + B(el[p]) + B(q) + B(g[q]) + cmp(x, x)
    return 6 + ln(n) + cmp(n, n) + 6 + cmp(k, n) + 5 + vector(g, n) + 4 + distinct(g) + 13 + 2 * J + cmp(3, 3) + 43 + 3 * cmp(0, 0) + 7 + loop(n, row, 1)
def group(A, m):
    T, M, g, w = A; n = len(T); k = len(g)
    r = 10 + 3 * J + cmp(4, 4) + 6 + cmp(0, n) + 22 + 2 * (6 + ln(n) + cmp(n, n)) + 4 + rows(T) + 5 + vector(M, n) + 5 + ids(T, M) + 6 + cmp(m, 0) + 7
    return r + assoc(T, None) if m == 0 else r + 1 + ln(k) + 8 + cmp(0, k) + 6 + words(T, g, w) + assoc(T, g)
def power(T, x, k):
    y = 0; i = 0; r = 0
    while True:
        r += 21 + B(y) + B(x) + inc(i); y = T[y][x]; i += 1; r += cmp(y, 0) + cmp(i, k)
        if y == 0: return r, i == k
        if i == k: return r + 1, False
        r += 6
def count(T, k):
    c = 0; r = 0
    for i in range(len(T)):
        p, hit = power(T, i, k); r += p + (2 + inc(c) if hit else 1); c += hit
    return r + loop(len(T), lambda i: 14), c
def price(x):
    A, D, m, c = x; S, T = A[0], D[0]; n = len(S); p = c.payload
    r = 1 + 10 + 3 * J + cmp(4, 4) + 22 + 5 + ln(n) + 6 + cmp(0, n) + 6 + cmp(m, 1) + 8 + group(A, m) + group(D, m) + 1 + 13 + 1
    if c.tag == 0:
        def step(i): return 16 + loop(n, lambda j: 37 + 2 * (B(i) + B(j)) + B(S[i][j]) + B(p[i]) + B(p[j]) + cmp(p[S[i][j]], p[S[i][j]]))
        r += 6 + ln(n) + cmp(n, n) + 5 + vector(p, n) + 4 + distinct(p) + 6 + loop(n, step)
    else:
        k, a, b = p; u, v = count(S, k), count(T, k); assert (u[1], v[1]) == (a, b)
        r += 9 + 2 * J + cmp(3, 3) + 16 + 24 + cmp(0, k) + cmp(k, n) + cmp(a, n) + cmp(b, n) + 7 + cmp(a, b) + 22 + u[0] + v[0] + cmp(a, a) + cmp(b, b)
    r = complex(r); return int(r.real), int(r.imag)
if __name__ == '__main__':
    D = sys.argv[1]; PROG = json.load(open(D + '/PROGRAM.json')); G = {k: parsed(v) for k, v in json.load(open(D + '/GROUPS.json')).items()}
    R = {}
    for l in open(D + '/DATA.jsonl'):
        r = json.loads(l)
        if r['kind'] in ('positive', 'negative'): R[r['id']] = (G[r['A']], G[r['B']], r['mode'], C('claim', r['claim'][0], parsed(r['claim'][1])))
    TAB = {r['id']: (int(r['W']), int(r['C'])) for r in csv.DictReader(open(D + '/PRICE-TABLE.tsv'), delimiter='\t')}
    if sys.argv[2] == 'table':
        bad = [k for k, x in R.items() if price(x) != TAB[k]]
        print('accepted runs in PRICE-TABLE.tsv', len(R), 'formula differs from table', len(bad), bad[:5])
        less = [k[:-2] for k in R if k.endswith('-1') and price(R[k])[0] >= price(R[k[:-2] + '-0'])[0]]; print('generator mode not cheaper:', less)
        full = {}
        for k, x in R.items():
            if x[2] == 0 and x[3].tag == 0: full.setdefault(len(x[0][0]), set()).add(price(x))
        print('full mode, map: prices by order (one each: only n matters)', full)
        import random
        rnd = random.Random(5); s = {}; big = {}; made = 0
        for k, v in G.items():
            n = len(v[0])
            if k in ('loop10', 'quasi5') or n > 12: continue
            for _ in range(3):
                q = (0,) + tuple(rnd.sample(range(1, n), n - 1)); x = (v, cert(rename(v[0], q)), 0, iso(q)); s.setdefault(n, set()).add(price(x)); made += 1
                if k == 'A4': big[k, 0] = x
                if k == 'C12': big[k, 1] = x[:2] + (1,) + x[3:]
        print('random relabellings', made, 'prices per order', [len(s[n]) for n in sorted(s)], 'equal to the above', s == full)
        for k, x in big.items():
            W, Q = price(x); a = run_real(PROG, x, W=W, Cc=Q); print('evaluator, exact grant', *k, a); bad += [] if a[:3] == ('isomorphic.0(⟨⟩)', W, Q) else [k]
        sys.exit(bool(bad))
    i, N = map(int, sys.argv[3].split('/')); bad = done = 0
    cap = int(sys.argv[4]) if len(sys.argv) > 4 else 90000
    todo = [(k, x) for k, x in R.items() if price(x)[0] < cap]
    for k, x in todo[i::N]:
        W, Q = price(x); want = 'isomorphic.0(⟨⟩)' if x[3].tag == 0 else 'nonisomorphic.0(⟨⟩)'
        a = run_real(PROG, x, W=W, Cc=Q); b = run_real(PROG, x, W=W - 1, Cc=Q); c = run_real(PROG, x, W=W, Cc=Q - 1); done += 1
        if a[:3] != (want, W, Q) or b[0] != ('stop', 'work') or c[0] != ('stop', 'construction'): bad += 1; print('DIFFERS', k, W, Q, a, b, c)
    print(sys.argv[3], 'inputs', done, 'each with the exact grant, one work less, one construction less; differ', bad); sys.exit(bool(bad))
