"""usage: large_and_price.py AUTHOR seed [draws]   Random forms n = 3..6 with honest, scaled and cheating certificates; the price
bound of PRICE.md recomputed from PROGRAM.json; A_n for n = 1..38; the three inequalities expanded as polynomials."""
import collections, random, time
from lib import *
t0 = time.time(); R = random.Random(int(sys.argv[2])); P = machine(); cnt = collections.Counter(); bad = 0; tight = [0, 0, 0]; big = 0
bits = lambda x: x.bit_length() or 1
D = PROG['definitions']; LOOPS = {d for d in D if any(a[0] == 'call' and a[1] == d for a in D[d]['sites'].values())}
def K(f): return len(D[f]['sites']) + sum(K(a[1]) for a in D[f]['sites'].values() if a[0] == 'call' and a[1] not in LOOPS)
KK = {f: K(f) for f in sorted(LOOPS | {'checkForm'})}; assert KK == json.load(open(AUTHOR + '/BLOCKS.json')), KK
def dig(v): return bits(abs(iz(v))) if isz(v) else bits(v) if type(v) is int else max(map(dig, v), default=1)
def bound(v):
    n, _, m, _ = v; H = 4 * dig(v) + 2 * bits(n + 1) + 12; k = KK
    E = 1 + k['checkForm'] + (n + 1) * k['matScan'] + n * (n + 1) * k['vecScan'] + (1 + n * (n + 1)) * k['symScan']
    if m == 2: E += (n + 1) * (k['vecScan'] + k['nonzero'] + k['quadratic']) + n * (n + 1) * k['rowDot']
    else:
        E += (n + 1) * k['matScan'] + (n + 1) ** 2 * k['vecScan'] + (1 + n * (n + 1)) * (k['triScan'] + k['matrixIdentity']) + (n + 1) * k['weightScan'] + n * n * (n + 1) * k['tripleDot']
        if m == 1: E += (n + 1) * (k['vecScan'] + k['nonzero'] + k['kernel']) + n * (n + 1) * k['rowDot']
    E *= 1 + (H + 3) * k['ladder']; return E * (5 * H + 4 + 4 * bits(4 * H + 4)), E * (H + 1), E
def test(v, tag, cls=None, need=None):
    global bad, big
    r = P.run(v); a = answer(r); e = valid(v); cnt[tag, a] += 1
    ok = a == e and (a is None or cls is None or a == cls) and (need is None or a == need)
    if a is not None:
        B = bound(v); ok &= all(x <= b for x, b in zip(r[2:5], B)); big = max(big, dig(v))
        for i in range(3): tight[i] = max(tight[i], r[2 + i] / B[i])
    if not ok: bad += 1; print('FAULT', tag, text(v)[:300], a, e, cls)
    return r
def gram(n, m, c): X = [[R.randint(-c, c) for _ in range(n)] for _ in range(m)]; return [[sum(r[i] * r[j] for r in X) for j in range(n)] for i in range(n)]
for it in range(int(sys.argv[3]) if len(sys.argv) > 3 else 700):
    n = R.randint(3, 6); kind = R.choice(['gram', 'rank', 'near', 'any'])
    A = gram(n, n + 1, 3) if kind == 'gram' else gram(n, R.randint(0, n - 1), 3)
    if kind == 'near': i = R.randrange(n); A[i][i] -= 1
    if kind == 'any': A = [[R.randint(-9, 9) for _ in range(n)] for _ in range(n)]; A = [[A[min(i, j)][max(i, j)] for j in range(n)] for i in range(n)]
    c = decide(A); v = build(A); test(v, 'honest ' + kind, c, c)
    if v[2] < 2:
        h, k, T, w, x = v[3]; s, u = R.getrandbits(R.choice([3, 40, 200])) + 1, R.getrandbits(R.choice([3, 40, 200])) + 1
        test(v[:3] + ((h * s, k * u, zm([[iz(a) * s for a in r] for r in T]), zv([iz(a) * u for a in w]), x),), 'scaled', c, c)
        test((n, v[1], 1 - v[2], (h, k, T, w, x)), 'other mode', c); test((n, v[1], 1 - v[2], (h, k, T, w, () if x else zv([1] + [0] * (n - 1)))), 'other mode, field fitted', c)
        for _ in range(4):
            i, j = R.randrange(n), R.randrange(n); d = R.choice([-1, 1]); W = list(w); W[i] = z(iz(W[i]) + d); M = [list(r) for r in T]; M[i][j] = z(iz(M[i][j]) + d)
            test((n, v[1], v[2], (h, k, T, tuple(W), x)), 'weight changed', c); test((n, v[1], v[2], (h, k, tuple(map(tuple, M)), w, x)), 'triangle changed', c)
            B = [list(r) for r in v[1]]; B[i][j] = B[j][i] = z(iz(B[i][j]) + d); B = tuple(map(tuple, B)); test((n, B, v[2], v[3]), 'form changed', decide([[iz(a) for a in r] for r in B]))
    else:
        x = list(v[3]); i = R.randrange(n); test((n, v[1], 2, zv([iz(a) + R.randint(-1, 1) for a in x])), 'point moved', c)
        # false strict and semidefinite claims for a form that is negative somewhere: elimination that ignores the sign
        M = [[Q(a) for a in r] for r in A]; L = [[Q(i == j) for j in range(n)] for i in range(n)]
        if all(M2 for M2 in [det([r[:k] for r in A[:k]]) for k in range(1, n)]):
            for p in range(n):
                for r in range(p + 1, n):
                    f = L[r][p] = M[r][p] / M[p][p]
                    for q in range(n): M[r][q] -= f * M[p][q]
            d = [M[i][i] for i in range(n)]; h = lcm(1, *[a.denominator for r in L for a in r]); k = lcm(1, *[a.denominator for a in d]); T = zm([[int(a * h) for a in r] for r in L]); w = [int(a * k) for a in d]
            for g, name in ((lambda a: a, 'exact product with a negative weight'), (abs, 'weights made positive'), (lambda a: max(a, 0), 'weights cut at zero')):
                test((n, v[1], 0, (h, k, T, zv([g(a) for a in w]), ())), name, c); test((n, v[1], 1, (h, k, T, zv([g(a) for a in w]), v[3])), name, c)
# giant numbers in a form of dimension one: the bound must grow with the digits
for b in (10, 100, 1000, 5000): h = 3 ** b; test((1, zm([[1]]), 0, (h, 7 ** b, zm([[h]]), zv([7 ** b]), ())), 'n=1 giant', 0, 0)
for k, c in sorted(cnt.items(), key=str): print(*k, c)
print('largest digits', big, 'largest share of the bound used: work %.2e construction %.2e events %.2e' % tuple(tight))
def An(n): return [[2 if i == j else -(abs(i - j) == 1) for j in range(n)] for i in range(n)]
row = []
for n in range(1, 39):
    v = build(An(n)); assert valid(v) == 0; r = P.run(v, 10**7); row.append((n, r[0], r[2]))
    if n < 23: ok = r[0] == 'result' and answer(r) == 0 and r[2] >= 154 * n**3 + 23 * n * (n - 1)**2; 
    else: ok = r[0] == 'stop-work'
    bad += not ok
    if not ok: print('FAULT A_n', row[-1])
print('A_n', row); print('floor at 39:', 154 * 39**3 + 23 * 39 * 38**2)
auth = {json.loads(l)['n']: json.loads(l).get('W') for l in open(AUTHOR + '/SCALE-PROBES.jsonl')}; print('A_1..A_22 work equal to the author:', all(auth[n] == w for n, k, w in row if n < 23))
# the inequalities: difference as a polynomial, coefficients by evaluation on unit points, against FORMS.json
F = json.load(open(AUTHOR + '/FORMS.json'))
S = {'rank-one': (2, 1, lambda x, y: x*x + y*y - 2*x*y), 'school-CS3': (3, 1, lambda x, y, s: 3*(x*x + y*y + s*s) - (x+y+s)**2), 'school-strict': (2, 2, lambda x, y: x*x + x*y + y*y)}
for key, (n, c, f) in S.items():
    e = lambda *I: f(*[int(i in I) for i in range(n)]); A2 = [[2*c*e(i) if i == j else c*(e(i, j) - e(i) - e(j)) for j in range(n)] for i in range(n)]
    ok = A2 == [[2*a for a in r] for r in F[key]['A']] and valid(unpack(F[key]['certificate'])) == decide(F[key]['A']); bad += not ok; print('inequality', key, 'times', c, 'matrix', F[key]['A'], 'ok' if ok else 'FAULT')
print('cases', sum(cnt.values()), 'faults', bad, f'seconds {time.time()-t0:.0f}', 'PASS' if not bad else 'FAIL')
