"""Recompute the report's panel (1,303 graphs, both programs), tables 2, 5 and 8 with meter.c and hand formulas; compare with the author's data files row by row.
usage: panel_check.py METER DELIVERY SCRATCH"""
import sys, csv, json, random, itertools, subprocess
from check_formula import cmp, add, b, paid
meter, src, scr = sys.argv[1:]
def met(arm, A):
    open(scr+'/p.txt', 'w').write('\n'.join(''.join(map(str, r)) for r in A))
    return {k: int(v) for k, v in (x.split('=') for x in subprocess.run([meter, arm, '17', '0', f'file:{scr}/p.txt', str(len(A)), '0', '0'], capture_output=True, text=True).stdout.split() if '=' in x)}
def graph(n, bits):
    A = [[0]*n for _ in range(n)]
    for (i, j), x in zip(itertools.combinations(range(n), 2), bits): A[i][j] = A[j][i] = x
    return A
G = [(f'all-{n}-{x}', graph(n, [x >> i & 1 for i in range(n*(n-1)//2)])) for n in range(6) for x in range(1 << n*(n-1)//2)]
r = random.Random(264)
for i in range(200): n = r.randrange(1, 11); G.append((f'random-{i}', graph(n, [r.randrange(2) for _ in range(n*(n-1)//2)])))
for p in (5, 13, 17): q = {x*x % p for x in range(1, p)}; G.append((f'paley-{p}', [[int((j-i) % p in q) for j in range(p)] for i in range(p)]))
A = {(x['graph'], x['arm']): x for x in csv.DictReader(open(src+'/model-runs.csv'))}
tot = {a: dict.fromkeys(('paid', 'W', 'C', 'visits', 'looks', 'prune'), 0) for a in ('raw', 'colour')}; bad = low = plow = 0; ratio = []; md = {'raw': 0, 'colour': 0}; form = 0
for name, g in G:
    m = {a: met(a, g) for a in ('raw', 'colour')}; low += m['raw']['W'] < m['colour']['W']; plow += m['raw']['paid'] < m['colour']['paid']; ratio.append((m['colour']['W']/m['raw']['W'], name))
    n = len(g); form += paid(n, m['raw']['visits'], m['raw']['looks']) == m['raw']['paid']
    for a in m:
        x = A[name, a]; bad += [int(x[k]) for k in ('answer', 'visits', 'edge_looks', 'prunes', 'paid_events', 'W', 'C', 'max_open_activations')] != [m[a][k] for k in ('ans', 'visits', 'looks', 'prune', 'paid', 'W', 'C', 'depth')]
        md[a] = max(md[a], m[a]['depth'])
        for k in tot[a]: tot[a][k] += m[a][k]
print('graphs', len(G), 'rows different from model-runs.csv', bad, '; raw W lower on', low, '; raw paid lower on', plow, '; closed event formula holds on', form, '; greatest open depth', md); print(tot)
print('least colour/raw W ratio in the panel', min(ratio))
def nb(ns, u, v):
    W = 4+2+2+b(u)+1+1+1+1+b(len(ns))+1+1; C = b(len(ns)); i = 0
    while True:
        W += 2+cmp(i, len(ns)); C += 2
        if i == len(ns): return W+1, C
        W += 2+2+b(i)+1+cmp(ns[i], v); C += 2
        if ns[i] == v: return W+1, C
        W += 3+add(i, 1)+3; C += b(i+1); i += 1
def tg(ns, u, v):
    W = 4+2+2+b(u)+2; C = 0
    for x in ns:
        W += 1+5+1+cmp(x, v); C += 2
        if x == v: return W+1, C
        W += 5+2
    return W+2, C
for name, g in G[-3:]:
    n = len(g); N = [[j for j in range(n) if g[i][j]] for i in range(n)]; P = [(u, v) for u in range(n) for v in range(n)]
    print(name, 'matrix', sum(11+b(u)+b(v) for u, v in P), 0, 'tuple', *map(sum, zip(*(nb(N[u], u, v) for u, v in P))), 'tagged', *map(sum, zip(*(tg(N[u], u, v) for u, v in P))))
for p in (5, 13, 17):
    for a in ('raw', 'colour'):
        T = json.load(open(f'{src}/paley-{p}-{a}-tariffs.json')); L = met(a, dict(G)[f'paley-{p}']); c = {}
        for t in T: c[t['row'].split('.')[0]] = c.get(t['row'].split('.')[0], 0)+t['W']*t['count']
        print(p, a, 'tariff file sums to', sum(t['W']*t['count'] for t in T), sum(t['C']*t['count'] for t in T), 'of', L['W'], L['C'], '| largest', sorted(c.items(), key=lambda x: -x[1])[:3], '| section 8 saving', 23*L['looks'], 2*L['looks'])
