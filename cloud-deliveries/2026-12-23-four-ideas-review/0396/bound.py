"""Check 2. Attack on PROOF-BOUNDS.md: its bound M*E / H*E against many inputs of all 18 programs, in model.py.
usage: bound.py STUDY_FOLDER"""
import json, random, sys, resource
resource.setrlimit(resource.RLIMIT_AS, (2**30, 2**30))
from pathlib import Path
from model import run, bits
S = Path(sys.argv[1]); R = random.Random(396); bad = 0
def par(t, x):                                       # B, F, T, R typed in from the table in PROOF-BOUNDS.md
    if t == 'sum': n = x; return max(1, n, n*(n+1)//2), 1, n, 0
    if t == 'power': b, n = x; return max(1, b, n, b**n), 1, n, n*(b+1)
    if t == 'euclid': a, b = x; return max(1, a, b), 1, b, b*(max(a, b)+1)
    if t == 'search': A, g = x; return max([1, len(A), g] + A), 1, len(A), 0
    if t == 'fib': return max(1, x, 2**x), 1, x, 0
    if t == 'nested': n, m = x; return max(1, n, m, n*m), n+1, n+n*m, 0
def inputs(t):
    r = R.randrange
    if t in ('sum', 'fib'): return list(range(0, 41)) + [100]
    if t == 'power': return [[b, n] for b in range(5) for n in range(5)]
    if t == 'euclid': return [[a, b] for a in range(14) for b in range(14)] + [[1, 60], [60, 1], [89, 55], [2**40, 2**39]]
    if t == 'nested': return [[a, b] for a in range(6) for b in range(6)]
    return [[[], 0], [[], 5]] + [[[r(9) for _ in range(r(1, 9))], r(9)] for _ in range(120)]
def attack(S0, tag):
    worst = {}; viol = 0; count = 0; wrong = 0
    for t in ('sum', 'power', 'euclid', 'search', 'fib', 'nested'):
        for m in ('self', 'count', 'while'):
            d = json.loads((S/'programs'/f'{t}-{m}.json').read_text())['definitions']
            for x in inputs(t):
                v, F, T, Rr = par(t, x); B = bits(v); P = bits(4*B+4); M = 5*B+3+4*P; H = max(B, 4); E = 1 + (S0+1)*(2+2*F+T+Rr)
                if m == 'count' and t == 'euclid' and x[1] > 60: continue     # far too many turns to run
                q = run(d, x); count += 1
                wrong += q.result != want(t, x) or q.kind != 'return'
                over = q.maxpair[0] > M or q.maxpair[1] > H or len(q.ev) > E
                viol += over; worst[t] = max(worst.get(t, 0), len(q.ev)/E)
    print(tag, 'runs', count, 'wrong results', wrong, 'bound broken', viol, 'largest share of E used', {k: round(z, 2) for k, z in worst.items()})
    return viol, wrong
def want(t, x):
    from math import gcd
    if t == 'sum': return str(x*(x+1)//2)
    if t == 'power': return str(x[0]**x[1])
    if t == 'euclid': return str(gcd(*x))
    if t == 'search': return str(next((i for i, a in enumerate(x[0]) if a == x[1]), len(x[0])))
    if t == 'nested': return str(x[0]*x[1])
    a, b = 0, 1
    for _ in range(x): a, b = b, a+b
    return f'⟨{a},{b}⟩'
v, w = attack(80, 'S=80'); bad += bool(v or w)
v, _ = attack(12, 'planted S=12'); bad += not v; print('planted bound is caught' if v else 'PLANT MISSED')
print('# one event per kind against (M,H) for all widths up to 40')
from model import Run, V
k = 0
for a in range(1, 41):
    for b in range(1, 41):
        for z in {2**a-1, 2**(a-1)}:
            for y in {2**b-1, 2**(b-1)}:
                B = max(a, b, bits(z+y)); M = 5*B+3+4*bits(4*B+4)
                for op in ('add', 'sub', 'compare'):
                    q = Run({}); q.arith(op, V('n', z), V('n', y)); k += q.w > M or q.c > max(B, 4)
print('over (M,H):', k); bad += bool(k)
print('faults:', bad); sys.exit(bool(bad))
