"""usage: attack.py SRC REF SHARED : every certificate with small fields; wrong kinds, lengths, choices; false certificates on the reference evaluator."""
import sys, json, itertools, collections, random, copy, time
S, REF, SH = sys.argv[1:4]; sys.path.insert(0, SH); import refrun, tree
from tree import build, put, show, NONE
K = json.load(open(S + '/START-CHECK-48-18.json')); P = json.load(open(S + '/START-SUB-48-18.json')); chk, prod = build(K), build(P)
z = lambda s, v: ('c', 'zsign', s, v)
def eqs(a, b, d, p, q, x, y): return d * p == a and d * q == b and a * x + b * y == d
def expected(a, b, d, p, q, xs, xm, ys, ym):
    """the stated domain: equations, sign canonical, zero quotients at d = 0"""
    return not (xs and not xm) and not (ys and not ym) and (d > 0 or p == q == 0) and eqs(a, b, d, p, q, -xm if xs else xm, -ym if ys else ym)
def sweep(chk, amax, dmax, qmax, zmax, stop=False):
    n = collections.Counter(); wrong = []
    signs = [(0, m) for m in range(zmax + 1)] + [(1, m) for m in range(zmax + 1)]
    for a, b in itertools.product(range(amax + 1), repeat=2):
        for d, p, q in itertools.product(range(dmax + 1), range(qmax + 1), range(qmax + 1)):
            for (xs, xm), (ys, ym) in itertools.product(signs, repeat=2):
                r = chk(('t', a, b, ('t', d, p, q, z(xs, xm), z(ys, ym))))[0]; e = expected(a, b, d, p, q, xs, xm, ys, ym); n[r, e] += 1
                if r != int(e): wrong.append((a, b, d, p, q, xs, xm, ys, ym, r))
    return n, wrong
t = time.time(); n, w = sweep(chk, 4, 5, 5, 3); print('a,b 0..4, d,p,q 0..5, x,y -3..3 and negative zero: (answer, true?)', dict(n), 'wrong', len(w))
n = collections.Counter(); wrong = 0                       # larger pairs, fields near the truth, x and y in -8..8
for a, b in itertools.product(range(0, 13), repeat=2):
    f = prod(('t', a, b))[0]; d, p, q = f[1:4]
    for dd, pp, qq in {(d, p, q), (d + 1, p, q), (d, p + 1, q), (d, p, q + 1), (1, a, b), (0, 0, 0), (q, p, d), (d, q, p), (p, d, q)}:
        for x, y in itertools.product(range(-8, 9), repeat=2):
            r = chk(('t', a, b, ('t', dd, pp, qq, z(x < 0, abs(x)), z(y < 0, abs(y)))))[0]; e = expected(a, b, dd, pp, qq, x < 0, abs(x), y < 0, abs(y)); n[r, e] += 1; wrong += r != int(e)
print('a,b 0..12 near the truth, x,y -8..8:', dict(n), 'wrong', wrong)
# wrong kinds: 17 values in each of the five fields; strict truth needs three naturals and two canonical signed values
E = ('t',); U = [0, 1, 2, E, ('t', 0), ('t', 1, 1), NONE, ('c', 'option', 1, 0), ('c', 'option', 1, 1), ('c', 'order', 1, E), z(0, 0), z(0, 1), z(1, 0), z(1, 1), z(0, E), z(1, E), z(0, z(0, 1))]
def strict(a, b, f):
    if type(a) is not int or type(b) is not int or len(f) != 5 or any(type(v) is not int for v in f[:3]): return False
    if any(type(v) is int or v[0] != 'c' or v[1] != 'zsign' or type(v[3]) is not int for v in f[3:]): return False
    return expected(a, b, *f[:3], f[3][2], f[3][3], f[4][2], f[4][3])
bad, n = [], collections.Counter()
small = [0, 1, 2, E, NONE, z(0, 1), ('t', 1, 1)]
for a, b in (0, 0), (0, 1), (1, 0), (1, 1), (2, 2), (E, 0), (NONE, 1), (z(0, 1), 1):
    for f in itertools.product(small, small, small, U, U):
        r = chk(('t', a, b, ('t',) + f))[0]; e = strict(a, b, f); n[show(r), e] += 1
        if (r == 1) != e: bad.append((a, b, f, show(r)))
print('wrong kinds in fields: (answer, true?)', dict(n), 'accepted though false or refused though true:', len(bad), bad[:3])
# sizes
good = ('t', 6, 8, 3, z(1, 1), z(0, 3)); T = lambda *v: ('t',) + v
cases = {'good': T(48, 18, good), 'six fields': T(48, 18, good + (99,)), 'request with a fourth field': T(48, 18, good, 7), 'four fields': T(48, 18, good[:-1]), 'empty certificate': T(48, 18, E),
         'certificate a natural': T(48, 18, 5), 'certificate none': T(48, 18, NONE), 'request a natural': 5, 'request of two': T(48, 18), 'request zsign': z(0, 1), 'x of option.1': T(48, 18, T(6, 8, 3, ('c', 'option', 1, 1), z(0, 3))),
         'x of order.1': T(48, 18, T(6, 8, 3, ('c', 'order', 1, E), z(0, 3))), 'x plain natural': T(1, 1, T(1, 1, 1, 1, z(0, 0))), 'x = zsign.0(zsign.0(1))': T(1, 1, T(1, 1, 1, z(0, z(0, 1)), z(0, 0))), 'y = zsign.1(tuple)': T(1, 1, T(1, 1, 1, z(0, 1), z(1, E))),
         'y = zsign.0(tuple), b = 0': T(1, 0, T(1, 1, 0, z(0, 1), z(0, E))), 'd none': T(1, 1, T(NONE, 1, 1, z(0, 1), z(0, 0))), 'd tuple': T(0, 0, T(E, 0, 0, z(0, 0), z(0, 0))), 'qb none': T(0, 0, T(0, 0, NONE, z(0, 0), z(0, 0))), 'a none': T(NONE, 1, T(1, 0, 1, z(0, 0), z(0, 1))),
         'negative zero x': T(0, 12, T(12, 0, 1, z(1, 0), z(0, 1))), 'negative zero y': T(12, 0, T(12, 1, 0, z(0, 1), z(1, 0))), '(0,0) with x = 5, y = -7': T(0, 0, T(0, 0, 0, z(0, 5), z(1, 7))), '(0,0) d = 0, qa = 5': T(0, 0, T(0, 5, 0, z(0, 0), z(0, 0))),
         '(12,0) with y = 9': T(12, 0, T(12, 1, 0, z(0, 1), z(0, 9))), '(48,18) other x = 2, y = -5': T(48, 18, T(6, 8, 3, z(0, 2), z(1, 5))), 'smaller common divisor 2': T(48, 18, T(2, 24, 9, z(1, 1), z(0, 3))), '2,2: x=y=1, d=4': T(2, 2, T(4, 1, 1, z(0, 1), z(0, 1)))}
def both(v):
    r = chk(v); e = refrun.run(REF, put(K, v)); assert e.get('ending') == 'return', e
    s = e['result'] if type(e['result']) is str else str(e['result']); s = show(NONE) if s == 'none' else s
    assert (e['W'], e['C'], e['paid']) == r[1:], (v, e, r); assert s == show(r[0]), (s, show(r[0])); return show(r[0]), e['W'], e['C']
for k, v in cases.items(): print('  evaluator and own meter: %-34s' % k, *both(v))
R = random.Random(3); c = collections.Counter(); H = [0, 1, 2, 3, E, NONE, z(0, 1)]
for i in range(200):
    a, b = R.randrange(5), R.randrange(5); f = [R.randrange(5) for _ in range(3)] + [z(R.randrange(2), R.randrange(4)) for _ in range(2)]
    if i % 4 == 0: f[R.randrange(5)] = R.choice(U)
    if i % 4 == 1: f = list(prod(('t', a, b))[0][1:]); f[R.randrange(5)] = R.choice(U)
    if i % 4 == 2: f = list(prod(('t', a, b))[0][1:])
    v = both(T(a, b, T(*f))); c[v[0], strict(a, b, f)] += 1; assert (v[0] == '1') == strict(a, b, f)
print('200 random certificates on the evaluator, results and W, C, paid equal to own meter:', dict(c))
# refusal cost: a false certificate for (1,1)
for k in 4, 6, 8, 10: r = chk(T(1, 1, T(2**k, 2**k, 1, z(0, 0), z(0, 1)))); print('  (1,1) with d = q_a = 2^%d: answer %s, W=%d, additions %d' % (k, r[0], r[1], chk.calls['timesloop'] - 1))
print('  evaluator, 2^10:', both(T(1, 1, T(2**10, 2**10, 1, z(0, 0), z(0, 1)))))
# planted faults in the checker tree, each must show wrong answers in a small sweep
def plant(name, edit):
    d = copy.deepcopy(K); edit(d['program']['definitions'], d['pool']); n, w = sweep(build(d), 2, 2, 2, 2); print('planted:', name, '-> wrong answers', len(w), 'first', w[0] if w else None)
one = next(k for k, v in K['pool'].items() if v == 1); zero = next(k for k, v in K['pool'].items() if v == 0)
def f1(defs, p): [e.__setitem__(1, one) for e in defs['canonical']['sites'].values() if e == ['literal', zero]]
def f2(defs, p):                                         # minus,plus branch: exchange ax and by
    for e in defs['identity']['sites'].values():
        if e[0] == 'local' and e[1] in ('identity.ax', 'identity.by'): e[1] = 'identity.ax'
def f3(defs, p): s = defs['checkFields']['sites']; [e.__setitem__(1, 'checkFields.qa') for e in s.values() if e == ['local', 'checkFields.qb']]
plant('none (unchanged checker)', lambda d, p: None); plant('negative zero allowed', f1); plant('by read as ax', f2); plant('q_b read as q_a', f3)
print('seconds', round(time.time() - t))
