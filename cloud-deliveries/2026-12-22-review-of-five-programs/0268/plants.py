"""Every 4-set planted. usage: plants.py REF DOC all|eval N   (all: my interpreter, all 2,380 sets; eval: N random ones on the evaluator)
(p) the 4-set filled with ones in DOC's own table; (s) the 4-set alone, in an empty graph; (m) the same minus one of its pairs, all six ways"""
import sys, json, itertools as I, random, collections
sys.path.insert(0, sys.path[0] + '/../shared'); import refrun, interp
ref, f, mode, *n = sys.argv[1:]; d = json.load(open(f)); T = interp.pool(d)['graph']; Z = [[0] * 17 for _ in range(17)]
def ones(t, ps):
    t = [list(r) for r in t]
    for a, b in ps: t[a][b] = t[b][a] = 1
    return tuple(map(tuple, t))
sets = list(I.combinations(range(17), 4)); c = collections.Counter()
if mode == 'all':
    for Q in sets:
        P = list(I.combinations(Q, 2)); c['p', interp.run(d, ones(T, P))['result']] += 1; c['s', interp.run(d, ones(Z, P))['result']] += 1
        for e in P: c['m', interp.run(d, ones(Z, [x for x in P if x != e]))['result']] += 1
else:
    rnd = random.Random(268); k = int(n[0])
    for i, Q in enumerate(rnd.sample(sets, k)):
        P = list(I.combinations(Q, 2)); e = rnd.choice(P)
        for kind, t in [('s', ones(Z, P)), ('m', ones(Z, [x for x in P if x != e]))] + ([('p', ones(T, P))] if i % 5 == 0 else []):
            x = interp.put(d, t); a = refrun.run(ref, x); m = interp.run(x); c[kind, a['result']] += 1
            assert (a['result'], a['W'], a['C'], a['paid']) == (m['result'], m['W'], m['C'], m['paid'])
print(d['start'], mode, *n, {f'{a} -> {b}': v for (a, b), v in sorted(c.items())})
