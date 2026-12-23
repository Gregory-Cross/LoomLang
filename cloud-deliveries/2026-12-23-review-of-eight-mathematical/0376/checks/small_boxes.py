"""Every small case. usage: small_boxes.py AUTHOR part shard shards   part = cheat | point | complete2 | complete3 | mutate
Each run: program answer == valid() (own rules), and every stated class == decide() (principal minors)."""
import collections, random, time
from lib import *
part, sh, N = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); t0 = time.time()
P = machine(); cnt = collections.Counter(); bad = 0
truth = {}
def cls(A):
    k = str(A)
    if k not in truth: truth[k] = decide(A)
    return truth[k]
def test(v, tag, need=None):
    global bad
    r = P.run(v); a = answer(r); e = valid(v); cnt[tag, 'refused' if a is None else f'form.{a}'] += 1
    ok = a == e and (a is None or a == cls(matrix(v))) and (need is None or a == need) and r[0] == 'result'
    if a is None: cnt['ending', show(r[1])] += 1
    if not ok: bad += 1; print('FAULT', tag, text(v), r[:2], 'rules', e) if bad < 6 else None
    return r
def job():
    if part == 'cheat':
        # all T in [-2,2]^4 (NOT only triangular), w in [-2,2]^2, h,k in 1..2 whose product is h^2 k A with integral A; both modes
        # h or k = 0 with the product 0 : A = -1, 0 on the diagonal
        for h in range(3):
            for k in range(3):
                for t in itertools.product(range(-2, 3), repeat=4):
                    T = (t[:2], t[2:])
                    for w in itertools.product(range(-2, 3), repeat=2):
                        G = [[sum(T[i][l] * w[l] * T[j][l] for l in (0, 1)) for j in (0, 1)] for i in (0, 1)]; s = h * h * k
                        if s == 0:
                            if any(map(any, G)): continue
                            As = [[[-1, 0], [0, 0]], [[1, 0], [0, 1]]]
                        else:
                            if any(a % s for r in G for a in r): continue
                            As = [[[a // s for a in r] for r in G]]
                        for A in As:
                            yield (2, zm(A), 0, (h, k, zm(T), zv(w), ())), 'cheat mode0', None
                            x = (-A[0][1], A[0][0]) if A[0][0] or A[0][1] else (-A[1][1], A[1][0]) if A[1][1] else (1, 0)
                            yield (2, zm(A), 1, (h, k, zm(T), zv(w), zv(x))), 'cheat mode1', None
    if part == 'point':
        for a in range(-4, 5):
            for x in range(-4, 5): yield (1, zm([[a]]), 2, zv([x])), 'point n=1', None
        for m in itertools.product(range(-2, 3), repeat=4):   # nonsymmetric ones included
            for x in itertools.product(range(-2, 3), repeat=2): yield (2, zm([m[:2], m[2:]]), 2, zv(x)), 'point n=2 ' + ('sym' if m[1] == m[2] else 'nonsym'), None
        for m in itertools.product(range(-1, 2), repeat=6):
            a, b, c, d, e, f = m
            for x in itertools.product(range(-1, 2), repeat=3): yield (3, zm([[a, b, c], [b, d, e], [c, e, f]]), 2, zv(x)), 'point n=3', None
    if part == 'complete2':
        yield build([]), 'complete n=0', 0
        for a in range(-20, 21): yield build([[a]]), 'complete n=1', cls([[a]])
        for a, b, d in itertools.product(range(-6, 7), repeat=3): A = [[a, b], [b, d]]; yield build(A), 'complete n=2', cls(A)
    if part == 'complete3':
        for a, b, c, d, e, f in itertools.product(range(-2, 3), repeat=6): A = [[a, b, c], [b, d, e], [c, e, f]]; yield build(A), 'complete n=3', cls(A)
    if part == 'mutate':
        def walk(v, path=()):
            yield path, v
            if type(v) is tuple:
                for i, y in enumerate(v): yield from walk(y, path + (i,))
        def put(v, p, y): return y if not p else v[:p[0]] + (put(v[p[0]], p[1:], y),) + v[p[0] + 1:]
        mats = [[]] + [[[a]] for a in range(-2, 3)] + [[[a, b], [b, d]] for a, b, d in itertools.product(range(-2, 3), repeat=3)]
        for A in mats:
            v = build(A); yield v, 'mutate base', cls(A)
            n = len(A)
            for m in (0, 1, 2, 3, 4, (), z(0)): yield put(v, (2,), m), 'mutate mode', None
            fakes = [(n, v[1], m, (1, 1, zm([[int(i == j) for j in range(n)] for i in range(n)]), zv([A[i][i] for i in range(n)]), y)) for m in (0, 1) for y in ((), zv([1] * n), zv([0] * n))]
            yield (n, v[1], 2, zv([0] * n)), 'mutate zero point', None
            for u in [v] + fakes:
                for p, y in walk(u):
                    if isz(y): new = [z(iz(y) + 1), z(iz(y) - 1), z(-iz(y)), iz(y) if iz(y) >= 0 else 0, Case('zrow', y.t, ()), Case('zrow', y.t, y), Case('zrow', 1 - y.t, y.v), Case('option', y.t, y.v), ()]
                    elif type(y) is int: new = [y + 1, max(0, y - 1), 0, 2 * y, z(y), (), NONE, Case('order', 1, ())]
                    else: new = [y + (z(0),), y + (0,), y + ((),), y[:-1], y[1:], (y,), y[::-1], 0, 1, z(0), NONE] + ([y[1:2] + y[:1] + y[2:]] if len(y) > 1 else [])
                    for q in new:
                        if q != y or type(q) != type(y): yield put(u, p, q), 'mutate field', None
i = -1; done = 0; last = None
for i, (v, tag, need) in enumerate(job()):
    if i % N == sh: test(v, tag, need); done += 1
for k, c in sorted(cnt.items()): print(*k, c)
print(part, f'shard {sh}/{N} cases {done} of {i+1} faults {bad} seconds {time.time()-t0:.0f}', 'PASS' if not bad and done else 'FAIL')
