"""sizes.py DIR0423 [IMAGE]: the price formula on sizes the contributor did not measure, and closed forms for E.
Other sizes of the same program families: Sylvester 2,4,8,16; Paley 4,8,12,20,24; Moore graphs K2 (n=2,d=1) and C5 (n=5,d=2); squares: the single square (n=1)."""
import sys, json
sys.dont_write_bytecode = True; sys.path.append(sys.argv[1])
import checkers as ch, price
from fractions import Fraction as F
from objects import *
image = sys.argv[2] if len(sys.argv) > 2 else None
if image: sys.path.append(__file__.rsplit('/', 2)[0]); import ev
def doc(name, v, d=None):
    n = len(v); old = ch.N[name], ch.matrix_b; ch.N[name] = n
    if d: ch.matrix_b = lambda a, b, c: old[1](a, b, d)
    try: return ch.document(name, v, ch.duties(name), f'n{n}')
    finally: ch.N[name], ch.matrix_b = old
def lagrange(P, x): 
    t = F(0)
    for i, (a, y) in enumerate(P):
        c = F(y)
        for j, (b, _) in enumerate(P):
            if j != i: c *= F(x-b, a-b)
        t += c
    return t
def coeff(P):  # coefficients of the interpolating polynomial, lowest first
    out = [F(0)]*len(P)
    for i, (a, y) in enumerate(P):
        q = [F(y)]
        for j, (b, _) in enumerate(P):
            if j != i: q = [(q[k-1] if k else 0)-(q[k]*b if k < len(q) else 0) for k in range(len(q)+1)]; q = [c/(a-b) for c in q]
        out = [x+y for x, y in zip(out, q)]
    return out
bad = 0
def one(name, label, v, d=None):
    global bad
    D = doc(name, v, d); a = price.run(D); s = ''; bad += a[0] != 1
    if image and a[1] < 1200000:
        c, o, e, _ = ev.run(image, D, limit=300); L = o.splitlines(); x = [l for l in L if b'"kind":"private-event"' in l]; r = json.loads(L[-1])['projection'].get('result'), *json.loads(x[-1])['committed_pair'], len(x)
        ok = r == a; bad += not ok; s = 'machine equal' if ok else f'machine DIFFERS {r}'
    print(label, a, s, flush=True); return a[3]
E = {}
for k in range(1, 5): E[2**k] = one('sylvester', f'Sylvester {2**k}', sylvester(k))
for q in (3, 7, 11, 19, 23): E[q+1] = one('sylvester', f'Paley {q+1}', paley(q))
pts = sorted((n, E[n]) for n in (2, 4, 8, 12)); c = coeff(pts)
print('E for a Hadamard certificate of order n, cubic through n=2,4,8,12:', [str(x) for x in c], '(1, n, n^2, n^3)')
for n in (16, 20, 24): print('  n =', n, 'formula', lagrange(pts, n), 'mine', E[n]); bad += lagrange(pts, n) != E[n]
for n, t in ((32, 360796), (64, 2752172)): print('  n =', n, 'formula', lagrange(pts, n), 'their table', t); bad += lagrange(pts, n) != t
one('petersen', 'K2 as (n,d)=(2,1)', mat(2, lambda i, j: i != j), 1); one('petersen', 'C5 as (n,d)=(5,2)', mat(5, lambda i, j: (i-j) % 5 in (1, 4)), 2)
print('BAD', bad)
