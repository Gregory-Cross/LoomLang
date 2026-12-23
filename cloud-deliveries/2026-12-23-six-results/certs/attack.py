"""attack.py STARTS_DIR IMAGE [plant]: looks for wrong certificates that the 0435 programs accept, and right ones they refuse.
The judge is direct arithmetic, not the contributor's oracle. 'plant' makes one inner check of each program say 1, to show that the search sees it."""
import sys, json, random, pathlib, copy; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from mini import Prog, swap, Case, NONE, show, nat, tup; import ev
from sympy import isprime
SD, IM = sys.argv[1:3]; plant = 'plant' in sys.argv; rnd = random.Random(59)
start = lambda n: json.load(open(f'{SD}/{n}-a4-pair.json'))
def prog(n, d=None):   # with 'plant' one inner check of each program says 1 to everything
    d = d or start(n)
    if plant:
        for f in ('gcd', 'bounded', 'check_rows'):
            if f in d['program']['definitions']: q = d['program']['definitions'][f]; q['root'] = 'px'; q['sites'] = {'px': ['literal', next(k for k, x in d['pool'].items() if x == 1)]}
    return Prog(d)
onmachine = []
# --- primes: every prime q <= 13, every k with n = kq+1, every n below q*q+3q, every witness a <= n+1, asked as one step
d = start('prime50')
p = prog(0, d); acc = wrong = steps = 0; missed = set(); got = set()
for q in (2, 3, 5, 7, 11, 13):
    for n in range(0, q*q + 3*q):
        for k in {(n-1)//q, 1, 0, q} if n else {0}:
            for a in range(n + 2):
                steps += 1; v = p.call('prime_step', q, n, k, a)
                if v == 1: acc += 1; got.add((q, n)); wrong += not isprime(n)
        if isprime(n) and n % q == 1 and n < q*q and (q, n) not in got: missed.add((q, n))
print(f'prime step: {steps} asked, {acc} accepted, {wrong} accepted for a composite, right steps without witness {sorted(missed)}')
# random long chains with one member changed
good = Prog(start('prime200')).lit(start('prime200')['admissions']['input']); chainrows, target = good; nw = 0; P = Prog(start('prime200'))
for _ in range(60):
    r = [list(x) for x in chainrows[:7]]; i = rnd.randrange(7); j = rnd.randrange(3); r[i][j] = max(0, r[i][j] + rnd.choice([-2, -1, 1, 2, 10**5]))
    t = r[-1][0]; v = P.run((tuple(map(tuple, r)), t)); true = isprime(t); nw += v == 1 and not true
print('chains with one member changed: 60, accepted with a composite target', nw)
for name, val in [('empty chain, target 2', ((), 2)), ('empty chain, target 1', ((), 1)), ('5 by (5,2,2)', (((5, 2, 2),), 5)), ('13 by 3,13', (((3, 1, 2), (13, 4, 2)), 13)), ('3', (((3, 1, 2),), 3)), ('7 (3,7)', (((3, 1, 2), (7, 2, 3)), 7)), ('row with a fourth member', (((3, 1, 2, 99),), 3))]:
    v = P.run(val); print('  ', name, '->', show(v)); onmachine.append(('prime200', val, v))
# --- graph, exhaustive for the programs with N = 12 is out of reach; mutations against a direct judge
def judge_graph(v, N):
    rows, a, b, c = v
    if len(rows) != N or any(x >> N for x in (*rows, a, b, c)): return 0
    col = [[j for j, m in enumerate((a, b, c)) if m >> i & 1] for i in range(N)]
    return int(all(len(x) == 1 for x in col) and all(col[i] != col[j] for i in range(N) for j in range(N) if rows[i] >> j & 1))
p = prog('color12'); g = p.lit(start('color12')['admissions']['input']); T = {0: 0, 1: 0}; dis = 0
for _ in range(30000):
    col = [rnd.randrange(3) for _ in range(12)]; m = [sum(1 << i for i in range(12) if col[i] == c) for c in range(3)]
    rows = [sum(1 << j for j in range(12) if col[i] != col[j] and rnd.random() < .5) for i in range(12)]
    w = rows + m
    for _ in range(rnd.randrange(3)): j = rnd.randrange(15); w[j] ^= 1 << rnd.randrange(14)
    v = (tuple(w[:12]), *w[12:]); r = p.run(v); T[int(r == 1)] += 1; dis += (r == 1) != judge_graph(v, 12)
print('graphs on 12 points:', T, 'differences from the judge', dis)
# --- matrix and polynomial: one entry changed, and pairs that keep the packed number (a carry)
M = 1 << 22
def judge_m(v):
    a, b, c, bp = v; n = len(a)
    return int(all(c[i][j] == sum(a[i][k]*b[k][j] for k in range(n)) for i in range(n) for j in range(n)))
for nm in ('matrix2', 'matrix8'):
    p = prog(nm); a, b, c, bp = p.lit(start(nm)['admissions']['input']); n = len(a); T = {0: 0, 1: 0}; bad = 0
    pack = lambda r: sum(x << 22*i for i, x in enumerate(r))
    for t in range(4000 if n == 2 else 400):
        A = [[rnd.choice([0, 1, 255, rnd.randrange(256)]) for _ in range(n)] for _ in range(n)]; B = [[rnd.choice([0, 255, rnd.randrange(256)]) for _ in range(n)] for _ in range(n)]
        Cc = [[sum(A[i][k]*B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]; Bp = [pack(r) for r in B]; what = rnd.randrange(5); i, j, k = (rnd.randrange(n) for _ in range(3))
        if what == 1: Cc[i][j] = max(0, Cc[i][j] + rnd.choice([-1, 1]))
        if what == 2 and j + 1 < n and Cc[i][j+1]: Cc[i][j] += M; Cc[i][j+1] -= 1      # same packed number
        if what == 3 and k != j: Cc[i][j], Cc[i][k] = Cc[i][k], Cc[i][j]
        if what == 4: Bp[i] += 1 << 22*rnd.randrange(n)                                    # wrong hint
        tu = lambda X: tuple(map(tuple, X)); v = (tu(A), tu(B), tu(Cc), tuple(Bp)); r = p.run(v); T[int(r == 1)] += 1
        bad += r == 1 and not judge_m(v); bad += r != 1 and judge_m(v) and what != 4
    print(nm, T, 'accepted wrong or refused right', bad)
for nm in ('poly31', 'poly63'):
    p = prog(nm); u, v, w = p.lit(start(nm)['admissions']['input']); T = {0: 0, 1: 0}; bad = 0; n = len(u)
    for t in range(300):
        U = [rnd.choice([255, rnd.randrange(256)]) for _ in range(n)]; V = [rnd.choice([255, rnd.randrange(256)]) for _ in range(n)]
        W0 = [sum(U[i]*V[k-i] for i in range(n) if 0 <= k-i < n) for k in range(2*n-1)]; W = W0[:]; what = rnd.randrange(4); j = rnd.randrange(2*n-2)
        if what == 1: W[j] += 1
        if what == 2: W[j] += M; W[j+1] -= 1
        if what == 3: W[j], W[j+1] = W[j+1], W[j]
        r = p.run((tuple(U), tuple(V), tuple(W))); T[int(r == 1)] += 1; bad += (r == 1) != (W == W0)
    print(nm, T, 'accepted wrong or refused right', bad)
# --- damaged kinds: each leaf or tuple replaced by another kind, a member dropped or added
def spots(v, at=()):
    yield at
    if tup(v):
        for i, x in enumerate(v): yield from spots(x, at + (i,))
def put(v, at, x): return x if not at else tuple(put(y, at[1:], x) if i == at[0] else y for i, y in enumerate(v))
def get(v, at):
    for i in at: v = v[i]
    return v
small = {'prime50': (((3, 1, 2), (7, 2, 3), (43, 6, 3)), 43), 'factor150': (21, 3, 7, ((3, 1, 2),), ((3, 1, 2), (7, 2, 3))), 'matrix2': None, 'color12': None, 'poly31': None}
for nm, val in small.items():
    p = prog(nm); val = val or p.lit(start(nm)['admissions']['input']); assert p.run(val) == 1, nm; n = 0; ok = []
    S = list(spots(val)); S = S if len(S) < 60 else rnd.sample(S, 60)
    for at in S:
        x = get(val, at); alts = [(), (x,), NONE, Case(('order', 1))] + ([5, x + x[-1:], x[:-1]] if tup(x) and x else [])
        for y in alts:
            v = put(val, at, y); r = p.run(v); n += 1
            if r == 1: ok.append((at, str(show(y))[:40]) if nat(y) is False else (at, y))
            if rnd.random() < .06: onmachine.append((nm, v, r))
    print(f'{nm}: {n} damaged inputs, accepted {len(ok)}:', ok[:12])
if plant: sys.exit()
bad = 0
for nm, v, r in onmachine:
    c, o, e, s = ev.run(IM, swap(start(nm), v)); got = ev.last(o)['projection'].get('result') if c == 0 else None
    want = show(r) if nat(r) or tup(r) else None
    if want is not None and got != want or c != 0 or (want is None and got in (0, 1)): bad += 1; print('EVALUATOR DIFFERS', nm, str(show(v))[:80], c, got, show(r), e)
print('of these run on the evaluator:', len(onmachine), 'differences', bad)
