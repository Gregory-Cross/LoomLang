"""Second reader's own check of 0264. usage: second_look_0264.py REF DELIVERY
1 exact mean of paid events of the raw program on G(n,1/2) and the worst case, against 8.64e10 a day. 2 both programs on K8 (and K8 minus 11 edges), K5, on the evaluator."""
import sys, json, os, itertools
from fractions import Fraction as F
from math import comb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import refrun
DAY = 864*10**8
def mean(n):
    q = sum(F(comb(n, k), 2**(k*(k-1)//2)) for k in range(0, min(n, 80)+1))   # terms beyond 80 are below 1e-600
    return q, 30+7*n+42*(q-1)+20*2*(q-1-n)
for n in 134, 443, 450, 451, 452: q, p = mean(n); print(n, 'E[Q] %.0f' % q, 'mean paid %.4g' % p, 'within a day', p <= DAY)
for n in 30, 31: p = 30+7*n+42*(2**n-1)+20*(2**n-1-n); print('K', n, 'raw paid %.4g' % p, p <= DAY)
def start(kind, n, E):
    d = json.load(open(f'{sys.argv[2]}/paley13-{kind}.json')); p = d['pool']; h = d['offered'][0]
    nat = {v: k for k, v in p.items() if type(v) is int}; con = {json.dumps(v): k for k, v in p.items()}
    def add(v):
        k = json.dumps(v)
        if k not in con: con[k] = f'zz{len(con)}'; p[con[k]] = v
        return con[k]
    rows = [add(['tuple', [nat[int((min(i, j), max(i, j)) in E)] for j in range(n)]]) for i in range(n)]
    d['admissions'][h] = add(['tuple', rows]); return d
for name, n, drop in ('K5', 5, 0), ('K8', 8, 0), ('K8 without a triangle+', 8, 8), ('K8 minus 11', 8, 11), ('K12', 12, 0):
    E = set(list(itertools.combinations(range(n), 2))[drop:]); a = {k: refrun.run(sys.argv[1], start(k, n, E)) for k in ('raw', 'colour')}
    print(name, {k: (r.get('result'), r['W'], r['C'], r['paid']) for k, r in a.items()})
