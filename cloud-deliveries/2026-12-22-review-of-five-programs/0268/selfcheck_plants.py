"""usage: selfcheck_plants.py REF SELFCHECK RED BLUE. (1) every 4-set made one-coloured in SELFCHECK's table (my interpreter); (2) controls and
three mutants of the author's program on the evaluator."""
import json, sys, itertools as I, collections
sys.path.insert(0, sys.path[0] + '/../shared'); import refrun, interp
ref, *fs = sys.argv[1:]; d, R, B = (json.load(open(f)) for f in fs); T = interp.pool(d)['graph']; c = collections.Counter()
def ch(t, m): t = [list(r) for r in t]; [t[a].__setitem__(b, x) for (a, b), x in m.items()]; return tuple(map(tuple, t))
def k4(Q, x): return {e: x for a, b in I.combinations(Q, 2) for e in ((a, b), (b, a))}
for col in (1, 0):
    for Q in I.combinations(range(17), 4): c[col, interp.run(d, ch(T, k4(Q, col)))['result']] += 1
print('SELFCHECK, every 4-set made one-coloured: (colour, answer) -> count', dict(c))
for n, m in ('pair 13,16 turned red', {(13, 16): 1, (16, 13): 1}), ('pair 15,16 turned blue', {(15, 16): 0, (16, 15): 0}), ('entry 16,14 only', {(16, 14): 1 - T[16][14]}), ('diagonal 0 only', {(0, 0): 1}):
    a = refrun.run(ref, interp.put(d, ch(T, m))); print('evaluator SELFCHECK', n, a['result'], a['W'], a['C'])
lone = ch([[0] * 17] * 17, k4((13, 14, 15, 16), 1))
def edit(x, what):
    x = json.loads(json.dumps(x)); s = x['program']['definitions']
    if what == 'best<5': x['pool']['n4'] = 5
    if what == 'main always 1 (s22 n0->n1)': s['main']['sites']['s22'] = ['literal', 'n1']
    if what == 'filter keeps the other colour (s12 n0->n1)': s['filter']['sites']['s12'] = ['literal', 'n1']
    return x
for w in ('unchanged', 'best<5', 'main always 1 (s22 n0->n1)', 'filter keeps the other colour (s12 n0->n1)'):
    out = [refrun.run(ref, edit(x, w)) for x in (R, B, interp.put(R, lone))]; print('evaluator author', w, '| red, blue, K4 13..16 alone:', [(o['result'], o['W'], o['C']) for o in out])
full = interp.put(R, tuple(tuple(int(i != j) for j in range(17)) for i in range(17))); a = refrun.run(ref, full); print('evaluator author, K17 all one colour:', a['ending'], a['result'] if 'result' in a else None, a['W'], a['C'])
