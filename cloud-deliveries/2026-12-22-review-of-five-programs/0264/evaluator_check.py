"""Compare meter.c (hand transcription) with the reference evaluator on many graphs, both programs; planted faults; wrong inputs.
usage: evaluator_check.py REF METER DELIVERY_DIR SCRATCH"""
import sys, json, subprocess, itertools, random, copy
sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/shared')
import refrun
ref, meter, src, scr = sys.argv[1:]
doc = {a: json.load(open(f'{src}/paley13-{a}.json')) for a in ('raw', 'colour')}
def rows(n, e): 
    A = [[0]*n for _ in range(n)]
    for u, v in e: A[u][v] = A[v][u] = 1
    return A
def start(arm, A, cap=17):
    d = copy.deepcopy(doc[arm]); pool = {'0': 0, '1': 1, '17': cap, 'empty': ['tuple', []], 'none': ['case', 'option', 2, 0, 'empty'], 'nil': ['case', 'list', 2, 0, 'empty']}; seen = {(): 'empty'}
    for x in sorted({x for r in A for x in r} - {0, 1, cap}): pool[f'x{x}'] = x
    name = lambda x: '17' if x == cap else str(x) if x < 2 else f'x{x}'
    lab = []
    for r in A:
        r = tuple(r)
        if r not in seen: seen[r] = f'r{len(seen)}'; pool[seen[r]] = ['tuple', [name(x) for x in r]]
        lab.append(seen[r])
    if A: pool['graph'] = ['tuple', lab]
    d['pool'] = pool; d['admissions'] = {'input': 'graph' if A else 'empty'}; return d
def met(arm, A, cap=17):
    f = f'{scr}/g.txt'; open(f, 'w').write('\n'.join(''.join(map(str, r)) for r in A))
    t = subprocess.run([meter, arm, str(cap), '0', 'file:' + f, str(len(A)), '0', '0'], capture_output=True, text=True).stdout.split()
    return {k: int(v) for k, v in (x.split('=') for x in t if '=' in x)}
def agree(e, m):
    k = ('local', 'literal', 'call', 'compare', 'add', 'sub', 'get', 'tuple', 'case')
    return e.get('ending') == 'return' and (e['result'], e['W'], e['C'], e['paid']) == (m['ans'], m['W'], m['C'], m['paid']) and all(e['events'].get(x, 0) == m[x] for x in k)
def brute(A):
    n = len(A); return max(sum(s >> i & 1 for i in range(n)) for s in range(1 << n) if all(A[i][j] for i in range(n) if s >> i & 1 for j in range(i) if s >> j & 1)) if n else 0
if __name__ == '__main__':
    rnd = random.Random(20261223); G = [('n0', [], 17), ('n1', [[0]], 17)]
    for n in (2, 3, 7, 10): G += [(f'K{n}', rows(n, itertools.combinations(range(n), 2)), 17), (f'empty{n}', rows(n, []), 17)]
    G += [('C9', rows(9, [(i, (i+1) % 9) for i in range(9)]), 17), ('cocktail12', rows(12, [(i, j) for i in range(12) for j in range(i) if i//2 != j//2]), 17), ('turan12/3', rows(12, [(i, j) for i in range(12) for j in range(i) if i % 3 != j % 3]), 17)]
    for i in range(26):
        n = rnd.randrange(2, 18); p = rnd.choice((.2, .5, .5, .8, .9)); p = min(p, .5) if n > 12 else p
        G.append((f'gnp n={n} p={p}', rows(n, [e for e in itertools.combinations(range(n), 2) if rnd.random() < p]), 17))
    for n, p in ((18, .5), (20, .5), (25, .5), (40, .3)): G.append((f'gnp n={n} p={p} cap=1000', rows(n, [e for e in itertools.combinations(range(n), 2) if rnd.random() < p]), 1000))
    bad = 0
    for name, A, cap in G:
        r = []
        for arm in ('raw', 'colour'):
            e, m = refrun.run(ref, start(arm, A, cap)), met(arm, A, cap); ok = agree(e, m) and (len(A) > 18 or e['result'] == brute(A)); bad += not ok
            r.append(f"{arm}: result={e.get('result')} visits={m['visits']} paid={e['paid']} W={e['W']} C={e['C']} {'EQUAL' if ok else 'DIFFERS ' + str(e)[:300]}")
        print(name, '|', ' | '.join(r), flush=True)
    print('GRAPHS', len(G), 'runs', 2*len(G), 'different', bad)
    print('PLANTED FAULTS (each must be caught)')
    A = G[20][1]; e = refrun.run(ref, start('colour', A)); m = met('colour', A)
    i, j = next((i, j) for i in range(len(A)) for j in range(i) if not A[i][j]); B = copy.deepcopy(A); B[i][j] = B[j][i] = 1
    print(' one edge added on the meter side only:', 'caught' if not agree(e, met('colour', B)) else 'MISSED')
    print(' W off by one:', 'caught' if not agree(e, dict(m, W=m['W']+1)) else 'MISSED')
    d = start('colour', A); s = json.dumps(d['program']); ex = d['program']['definitions']['nonadj']['sites']
    k = [x for x, y in ex.items() if y[0] == 'case_of' and y[2] == 'order'][0]; br = ex[k][3]; br[1][1], br[2][1] = br[2][1], br[1][1]
    wrong = [n for n, A, c in G if c == 17 and refrun.run(ref, dict(start('colour', A), program=d['program'], grant=dict(W=10**6, C=10**6))).get('result') != brute(A)]
    print(' nonadj branches exchanged (a class then holds neighbours): wrong answers on', len(wrong), 'graphs, e.g.', wrong[:3])
    print('INPUTS OUTSIDE THE DOMAIN')
    K3 = rows(3, [(0, 1), (0, 2), (1, 2)])
    for name, A in (('n=18, cap 17', rows(18, [(0, 1)])), ('loops on K3', [[1]*3]*3), ('one-way 0->1 only', [[0, 1], [0, 0]]), ('one-way 1->0 only', [[0, 0], [1, 0]]), ('entry 2 for an edge', [[0, 2], [2, 0]]), ('short row', [[0, 1, 1], [1], [1, 1, 0]]), ('row short at a place never read by raw', [[0, 1], [1]])):
        print(' ', name, *(f"{a}: {x.get('ending')} {x.get('result')} {x.get('error', '')}" for a in ('raw', 'colour') for x in [refrun.run(ref, start(a, A))]))
