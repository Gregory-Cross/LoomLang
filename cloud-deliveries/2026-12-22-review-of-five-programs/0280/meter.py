"""usage: meter.py SRC REF SHARED : own meter against 13 delivered totals, the reference evaluator, all 3,721 pairs, author's CSV, future prices."""
import sys, json, csv, random, math, collections
S, REF, SH = sys.argv[1:4]; sys.path.insert(0, SH); import refrun, tree
from tree import build, put, show, bits
load = lambda f: json.load(open(S + '/' + f))
P, K = load('START-SUB-48-18.json'), load('START-CHECK-48-18.json'); prod, chk = build(P), build(K)
F = load('START-PROPOSED-FUTURE.json'); fut = build(F)
# all delivered start documents carry the same program per entry
for a, b in (48, 18), (13, 8), (0, 0), (0, 12), (12, 0), (1, 1):
    for n, r in ('SUB', prod), ('CHECK', chk):
        d = load('START-%s-%d-%d.json' % (n, a, b)); v = tree.pool_value(d['pool'], d['admissions']['H']); x = r(v)
        assert (d['grant']['W'], d['grant']['C']) == x[1:3] and x == build(d)(v), (n, a, b)
sites = [s for f in __import__('glob').glob(S + '/START-*.json') for d in json.load(open(f))['program']['definitions'].values() for s in d['sites'].values()]
print('13 documents: grants equal my meter; sites', len(sites), 'call sites', sum(s[0] == 'call' for s in sites), 'written argument positions', sum(len(s[2]) for s in sites if s[0] == 'call'))
# future checker: build its document from the author's notation file CHECKFUTURE.json, same tree as the checker but times -> mul
import copy
def future_checker():
    d = copy.deepcopy(K)
    for f in d['program']['definitions'].values():
        for k, e in f['sites'].items():
            if e[0] == 'call' and e[1] == 'times': f['sites'][k] = ['prim', 'mul', e[2]]
    for x in 'times', 'timesloop': del d['program']['definitions'][x]
    return d
fchk = build(future_checker())
def val(z): assert z[1] == 'zsign' and (z[2] == 0 or z[3] > 0); return -z[3] if z[2] else z[3]
def fields(c): return c[1], c[2], c[3], val(c[4]), val(c[5])
def true(a, b, c):
    d, p, q, x, y = c; return d == math.gcd(a, b) and d * p == a and d * q == b and a * x + b * y == d
rows = {}
for i in range(1, 6):
    for r in csv.DictReader(open(S + '/SMALL-0%d.csv' % i)): rows[int(r['a']), int(r['b'])] = {k: int(v) for k, v in r.items()}
assert len(rows) == 3721
tot = collections.Counter(); bad = 0; steps = 0; W60 = None
for a in range(61):
    for b in range(61):
        c, w, k, n = prod(('t', a, b)); sl = prod.calls['subloop']; cc = fields(c); assert true(a, b, cc)
        d, p, q, x, y = cc
        if a and b: assert abs(x) <= b // d and abs(y) <= a // d
        else: tot['bound fails at a zero input'] += bool(d) and not (abs(x) <= b // d and abs(y) <= a // d)
        T = 0; m, l = a, b                                             # quotient sum = number of subtractions
        while l: T += m // l; m, l = l, m % l
        assert sl - 1 == (T if a and b else 0) and T <= max(a, b) or not (a and b)
        r, w2, k2, n2 = chk(('t', a, b, c)); assert r == 1
        loops = chk.calls['timesloop'] - 4; assert loops == min(d, p) + min(d, q) + min(a, abs(x)) + min(b, abs(y))
        f, w3, k3, n3 = fut(('t', a, b)); fc = fields(f); assert true(a, b, fc) and (not (a and b) or abs(fc[3]) <= b // d and abs(fc[4]) <= a // d)
        r, w4, k4, n4 = fchk(('t', a, b, f)); assert r == 1
        z = rows[a, b]
        mine = dict(a=a, b=b, d=d, qa=p, qb=q, x=x, y=y, sub_W=w, sub_C=k, sub_paid=n, sub_loop_calls=sl, check_W=w2, check_C=k2, check_paid=n2, div_W=w3, div_C=k3, div_paid=n3,
                    div_loop_calls=fut.calls['divisionloop'], checkFuture_W=w4, checkFuture_C=k4, checkFuture_paid=n4, future_x=fc[3], future_y=fc[4])
        bad += any(z[t] != v for t, v in mine.items())
        for t, v in dict(subW=w, subC=k, chkW=w2, chkC=k2, futW=w3, futC=k3, fchkW=w4, fchkC=k4, e3_checker_cheaper=w2 < w, e3_equal=w2 == w, e3_both=w2 < w and k2 < k, fut_cheaper=w4 < w3,
                         fut_equal=w4 == w3, fut_both=w4 < w3 and k4 < k3, same=c == f, paid=n + n2 + n3 + n4).items(): tot[t] += v
        for t, r in (('e3 at W ratio', w / w2),): tot[t] = max(tot[t], r)
print('3721 pairs, rows that differ from SMALL-*.csv:', bad); print(dict(tot))
for a, b in (48, 18), (60, 1), (0, 0): c = prod(('t', a, b)); f = fut(('t', a, b)); print((a, b), show(c[0]), c[1:], 'check', chk(('t', a, b, c[0])), 'future', show(f[0]), f[1:], 'its check', fchk(('t', a, b, f[0])))
# 50 pairs from FREEZE.md: Random(2802026), widths uniform 1..200, then that many bits with the top bit set
R = random.Random(2802026); g = collections.Counter(); auth = [json.loads(l) for l in open(S + '/FUTURE.jsonl')]
for i in range(50):
    n, m = R.randint(1, 200), R.randint(1, 200); a = (1 << n - 1) | R.getrandbits(n - 1) if n > 1 else 1; b = 0
    if n == 1: R.getrandbits(0)
    b = (1 << m - 1) | R.getrandbits(m - 1)
    f, w, k, n = fut(('t', a, b)); fc = fields(f); assert true(a, b, fc) and abs(fc[3]) <= b // fc[0] and abs(fc[4]) <= a // fc[0]
    r, w2, k2, n2 = fchk(('t', a, b, f)); assert r == 1; z = auth[i]
    g.update(futW=w, futC=k, chkW=w2, chkC=k2, cheaper=w2 < w, paid=n + n2, same_row=(z['a'], z['b'], *z['certificate'], *z['producer'][:3], *z['checker'][:3]) == (a, b, *fc, w, k, n, w2, k2, n2))
print('50 random pairs', dict(g))
# 148 refusals: the author's data as inputs only; my own classification and meter
def sg(z): return ('c', 'zsign', z[1], z[2])
n = q = 0
for l in open(S + '/REFUSALS.jsonl'):
    z = json.loads(l); d, qa, qb, x, y = z['cert']; r = chk(('t', z['a'], z['b'], ('t', d, qa, qb, sg(x), sg(y)))); n += 1
    X, Y = [-t[2] if t[1] else t[2] for t in (x, y)]
    eq = d * qa == z['a'] and d * qb == z['b'] and z['a'] * X + z['b'] * Y == d
    if eq: print('  equations hold, refused by an extra condition:', z['a'], z['b'], z['cert'])
    q += r[0] == 0 and list(r[1:]) == z['price'][:3]; tot['paid'] += r[3]
print('refusals', n, 'refused with equal W, C, paid:', q, '; paid events of small + 50 + 148:', tot['paid'] + g['paid'], '(REPORT 3,293,110)')
# Fibonacci
Fi = [0, 1]
while len(Fi) < 40: Fi.append(Fi[-1] + Fi[-2])
for k in range(3, 26):
    prod(('t', Fi[k], Fi[k - 1])); s = prod.calls['subloop'] - 1; fut(('t', Fi[k], Fi[k - 1])); assert (s, fut.calls['divisionloop'] - 1) == (k - 1, k - 2), k
print('Fibonacci k=3..25: k-1 subtractions, k-2 divisions')
for f in (1, 2, 3, 5, 9): prod(('t', 64 * f, 1)); assert prod.calls['subloop'] - 1 == 64 * f
# asymptotic: future price / L^3 on Fibonacci pairs of width L
Fi = [0, 1]
while len(Fi) < 1200: Fi.append(Fi[-1] + Fi[-2])
for k in 100, 200, 400, 800:
    L = bits(Fi[k]); c, w, cc, _ = fut(('t', Fi[k], Fi[k - 1])); _, w2, _, _ = fchk(('t', Fi[k], Fi[k - 1], c)); print('  Fibonacci L=%d future W/L^3=%.3f C/L^2=%.3f checker W/L^2=%.3f' % (L, w / L**3, cc / L**2, w2 / L**2))
# reference evaluator: 130 pairs, producer and checker
R = random.Random(7); pairs = {(0, 0), (0, 60), (60, 0), (60, 1), (1, 60), (60, 60), (59, 60), (55, 34), (1, 2), (2, 1)}
while len(pairs) < 130: pairs.add((R.randrange(61), R.randrange(61)))
ok = 0
for a, b in sorted(pairs):
    c, w, k, n = prod(('t', a, b)); e = refrun.run(REF, put(P, ('t', a, b))); assert e.get('result') == show(c) and (e['W'], e['C'], e['paid']) == (w, k, n), (a, b, e)
    z = rows[a, b]; assert (e['W'], e['C']) == (z['sub_W'], z['sub_C'])
    r = chk(('t', a, b, c)); e = refrun.run(REF, put(K, ('t', a, b, c))); assert e['result'] == 1 and (e['W'], e['C'], e['paid']) == r[1:] and (e['W'], e['C']) == (z['check_W'], z['check_C']); ok += 1
print('reference evaluator: producer and checker equal my meter and the CSV on', ok, 'pairs')
# planted: a price wrong by 1 must be noticed
tree.FAULT.add('price'); w = prod(('t', 48, 18))[1]; tree.FAULT.clear(); print('planted Compare +1: my meter gives', w, 'instead of 1147')
