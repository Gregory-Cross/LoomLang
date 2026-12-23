"""(A control must answer 0; a mutant answering anything else on it is noticed.) Which mutants stay unnoticed if a few planted control runs are added? usage: controls.py RED BLUE SELFCHECK
Two programs: the author's (red and blue run) and SELFCHECK (one run). First also: all flips and random relabellings on SELFCHECK."""
import sys, json, random, itertools as I, collections, interp
R, B, C = (json.load(open(f)) for f in sys.argv[1:]); sys.argv = ['x', *sys.argv[1:3]]
T, U = interp.pool(R)['graph'], interp.pool(B)['graph']; rng = range(17); pairs = list(I.combinations(rng, 2)); rnd = random.Random(7)
def ch(t, d): t = [list(r) for r in t]; [t[a].__setitem__(b, x) for (a, b), x in d.items()]; return tuple(map(tuple, t))
def go(doc, t, cap=80000):
    try: return interp.run(doc, t, cap)['result']
    except KeyError: return 'REFUSED'
K = collections.Counter
print('SELFCHECK: one entry flipped, 289 ways', K(go(C, ch(T, {(a, b): 1 - T[a][b]})) for a in rng for b in rng), '| one pair flipped both ways, 136', K(go(C, ch(T, {(a, b): 1 - T[a][b], (b, a): 1 - T[a][b]})) for a, b in pairs))
def rel(p): return tuple(tuple(T[p[a]][p[b]] for b in rng) for a in rng)
print('SELFCHECK: 40 random relabellings', K(go(C, rel(rnd.sample(list(rng), 17))) for _ in range(40)))
P = {n: ch(t, {e: 1 for a, b in I.combinations(Q, 2) for e in ((a, b), (b, a))}) for n, t, Q in (('red+K4 0,5,11,16', T, (0, 5, 11, 16)), ('blue+K4 13,14,15,16', U, (13, 14, 15, 16)))}
only = ch([[0] * 17] * 17, {e: 1 for a, b in I.combinations((13, 14, 15, 16), 2) for e in ((a, b), (b, a))}); P['K4 13..16 alone'] = only; P['K4 0..3 alone'] = ch([[0] * 17] * 17, {e: 1 for a, b in I.combinations(range(4), 2) for e in ((a, b), (b, a))})
P2 = {'pair 13,16 turned red': ch(T, {(13, 16): 1, (16, 13): 1}), 'pair 15,16 turned blue': ch(T, {(15, 16): 0, (16, 15): 0}), 'entry 16,14 only': ch(T, {(16, 14): 1 - T[16][14]}), 'one red pair turned blue': ch(T, {(0, 1): 0, (1, 0): 0}), 'one blue pair turned red': ch(T, {(0, 3): 1, (3, 0): 1}), 'entry 16,0 only': ch(T, {(16, 0): 0}), 'diagonal 0': ch(T, {(0, 0): 1}), 'entries 0 and 2': ch(T, {(a, b): 2 for a in rng for b in rng if T[a][b]}), 'diagonal 16': ch(T, {(16, 16): 1}), '16 rows': T[:16], 'rows of 18': tuple(r + (0,) for r in T)}
import io, contextlib
src = open(sys.path[0] + '/mutants.py').read().split('rnd = random')[0]; ns = {}; exec(src, ns); mut = ns['mut']
for title, doc, tabs, ctl, vals in ('author, red and blue run', R, (T, U), P, ('n0', 'n1', 'n4', 'n17', 'nil')), ('SELFCHECK, one run', C, (T,), P2, None):
    D = ns['D'] = doc['program']['definitions']; ns['mut'].__globals__['D'] = D; left = []; tot = 0
    for d, s, n in mut():
        old = D[d]['sites'][s]; D[d]['sites'][s] = n; r = [go(doc, t, 200000) for t in tabs]; tot += 'REFUSED' not in r
        if r == [1] * len(tabs): left.append((d, s, old, n, frozenset(k for k, t in ctl.items() if go(doc, t) == 0)))
        D[d]['sites'][s] = old
    print(f'\n{title}: {tot} runnable mutants, {len(left)} silent'); have = []
    for k in ctl: have.append(k); print('  silent also after controls', have, sum(all(c in x[4] for c in have) for x in left))
    for x in left:
        if len(x[4]) == len(ctl): print('   ', x[0] + '.' + x[1], json.dumps(x[2]), '->', json.dumps(x[3]))
# compare with 5 in place of 4 (pool n4 -> 5): named in the card
R['pool']['n4'] = 5; g = {**{k: go(R, t) for k, t in P.items()}, 'red': go(R, T), 'blue': go(B, U)}; print('\nauthor with best<5 (red doc):', g)
