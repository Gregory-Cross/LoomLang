"""Compares own meter output with COUNTS-*.json of the delivery (every number), and tests all its formulas,
including t=10. Own matchings, matrix and rank. usage: compare.py DELIVERY RUNDIR"""
import json, sys, hashlib, itertools
from math import comb, factorial, prod
Q, R = sys.argv[1], sys.argv[2]
sha = lambda o: hashlib.sha256(json.dumps(o, separators=(',', ':'), sort_keys=True).encode()).hexdigest()
def load(t, a):
    o = {'P': {}, 'F': {}, 'K': {}, 'C': {}, 'M': []}
    for l in open(f'{R}/{t}-{a}.out'):
        w = l.split()
        if w[0] == 'R': o['R'] = [int(w[i]) for i in (1, 3, 5, 7, 9)]
        elif w[0] == 'P': o['P'][w[1]] = [int(w[2]), int(w[3]), w[4]]
        elif w[0] == 'F': o['F'][w[1]] = list(map(int, w[2:]))
        elif w[0] == 'K': o['K'][w[1]] = (list(map(int, w[2:5])), list(map(int, w[6:])))
        elif w[0] == 'C': o['C'][w[1]] = int(w[2])
        elif w[0] == 'M': o['M'].append((w[1], list(map(int, w[2:5])), w[5] if len(w) > 5 else ''))
        elif w[0] == 'L': assert w[2:] == ['0', '0', '0']
    return o
def matchings(v):
    if not v: yield (); return
    for i in range(1, len(v)):
        for m in matchings(v[1:i] + v[i+1:]): yield ((v[0], v[i]),) + m
def mate(m):
    p = [0] * (2 * len(m))
    for x, y in m: p[x] = y; p[y] = x
    return p
def hops(a, b):
    x, n = b[a[0]], 1
    while x: x, n = b[a[x]], n + 1
    return n
bad = n = 0
def eq(name, x, y):
    global bad, n; n += 1
    if x != y: bad += 1; print('DIFF', name, x, y)
bits = lambda x: max(1, x.bit_length())
for t in (4, 6, 8, 10):
    k = t // 2; ms = [mate(m) for m in matchings(tuple(range(t)))]; N = len(ms)
    eq('N', N, prod(range(t - 1, 0, -2))); eq('distinct', len(set(map(tuple, ms))), N)
    H = 0; A = {}
    for i, a in enumerate(ms):
        for j, b in enumerate(ms): z = hops(a, b); H += z; A[i, j] = int(z == k)
    ones = sum(A.values()); eq('ones', ones, factorial(t - 1)); eq('each row', {sum(A[i, j] for j in range(N)) for i in range(N)}, {prod(range(2, t, 2))})
    rows = [sum(A[i, j] << j for j in range(N)) for i in range(N)]; piv = {}
    for r in rows:
        while r and r.bit_length() in piv: r ^= piv[r.bit_length()]
        if r: piv[r.bit_length()] = r
    eq('rank', len(piv), 2 ** (k - 1))
    print('t', t, 'matchings', N, 'ones', ones, 'hops', H, 'rank', len(piv))
    # formulas of FORECAST.md
    E = [prod(t - 2 * i - 1 for i in range(j)) for j in range(k + 1)]; S = sum(E); P = S - N
    Rr = sum(E[j] * (t - 2 * j) * (t - 2 * j - 1) // 2 for j in range(k))
    df = lambda q: prod(range(q, 0, -2))
    eq('H formula', H, N * sum(r * comb(k-1, r-1) * 2 ** (r-1) * factorial(r-1) * df(2 * (k-r) - 1) for r in range(1, k + 1)))
    pair = 13*t + 15 + 23*N + 28*P + 2 + 29*(S-1) + 2*P + 11*(Rr-S+1) + 2*(S-1) + (N*(52 + 40 + 29*k + 19*(k*(k-1) + (8-t)*k) + 2*(8-t)) if t <= 8 else 2*N)
    B = N*N + (2*H - N*N) * sum(bits(v) for v in range(1, t)) // (t - 1); m = 22*N*N + 13*H + 33*N + 2
    # the elimination path, on the order the program itself uses (reverse of its emission)
    f8 = load(8, 'fold') if t == 8 else None
    order = None
    for a in ('fold', 'eight'):
        o = load(t, a); F = o['F']
        eq('phases sum', [sum(F[p][i] for p in F) for i in range(3)], o['R'][1:4]); eq('answer', o['R'][0], 2 ** (k - 1))
        eq('pairs', F['pairs'][0], pair); eq('clock', F['clock'][0], 10*k - 6)
        if t <= 8: eq('matrix', F['matrix'], [m, m + 2*H + B + 12*N*N + 14*N, 5*N*N + 8*N])
        else: print('  matrix phase', F['matrix'], 'forecast interval holds', 161368202 <= F['matrix'][0] <= 691825052, 'packed C formula', 5*N*N + 8*N)
        em = next(x[2] for x in o['M'] if x[0] == 'pairings').strip(',').split(',')
        if t <= 8: pl = [[int(c) for c in x[:t]] for x in em]
        else: pl = [mate([(int(x[i]), int(x[i+1])) for i in range(0, t, 2)]) for x in em]
        eq('pair set', set(map(tuple, pl)), set(map(tuple, ms))); pl = pl[::-1]
        T = [[int(hops(x, y) == k) for y in pl] for x in pl]
        got = [[int(c) for c in x[2]] for x in o['M'] if x[0] == 'row'][::-1]; eq('table', got, T)
        cur = [sum(b << i for i, b in enumerate(r)) for r in T]; A_ = X = L = O = r_ = 0; q8 = 0; w8 = {}
        for j in range(N):
            out = []; p = None; ell = N - 1 - j
            for r in cur:
                A_ += 1; x = r >> 1
                if not r & 1: out.append(x)
                elif p is None: p = x; r_ += 1
                else:
                    X += 1; L += ell; O += x.bit_count(); g, q = divmod(ell, 8); q8 += 125*g + (3 if q == 0 else 15*q + 1); out.append(x ^ p)
                    if ell not in w8: w8[ell] = 1
            cur = out[::-1]
        base = 21*A_ + r_ + 8*X + 11*N + 5; cb = 5*A_ - 3*r_ + 6*X + 6*N + sum(bits(i) for i in range(1, r_ + 1))
        eq(a + ' rank paid', F['rank'][0], base + (32*L + O + 7*X if a == 'fold' else q8 + O)); eq(a + ' rank C', F['rank'][2], cb + (10*L if a == 'fold' else 5*L))
        eq('frames', o['R'][4], 5 if a == 'fold' else max(5, 3 + (N - 1) // 8))
        print('  ', a, 'A X L ones', A_, X, L, O, 'phases', F, 'total', o['R'])
        if t == 10: continue
        c = json.load(open(f'{Q}/COUNTS-{t}-{a}.json'))
        eq('totals', [c['answer'], c['paid'], c['W'], c['C'], c['frames']], o['R']); eq('peaks', c['peaks'], o['P']); eq('phases', c['phases'], F)
        eq('by', c['by'], {x: y[0] for x, y in o['K'].items() if x in c['by']}); eq('records', c['records'], {x: y[1] for x, y in o['K'].items() if y[1][0]})
        eq('calls', {x: y for x, y in c['calls'].items()}, {x: y for x, y in o['C'].items() if y})
        eq('mates', c['tables']['mates'], pl); eq('table json', c['tables']['table'], T); eq('table sha', c['control']['table_sha'], sha(T)); eq('L', c['xor_seq_cells'], L)
        mil = {}; rn = 0
        for f, s, v in o['M']:
            if f == 'row': rn += 1; mil['matrix-row-%d' % rn] = (s, sha([int(z) for z in v]))
            if f == 'pairings': mil['pairings-return'] = (s, sha(pl[::-1]))
            if f == 'timefuel': mil['clock-return'] = (s, sha(int(v) + 1)); eq('clock', int(v), k - 1)
            if f == 'matrix': mil['matrix-return'] = (s, sha(T))
            if f == 'eliminate': mil['rank-return'] = (s, sha(int(v)))
        for x in c['milestones']: eq(x['label'], [x['step'], *x['spent'], x['digest']], [*mil[x['label']][0], mil[x['label']][1]])
        print('     record rows', sum(y[1][0] for y in o['K'].values()), 'bytes', sum(y[1][1] for y in o['K'].values()), 'milestones', len(c['milestones']))
print('comparisons', n, 'differences', bad); sys.exit(bad > 0)
