"""loop.py AUTHORDIR: event lists derived by hand from DEFINITION.md/PRICES.md, against unified.py, at every grant; then e3_model.py."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import unified as U, e3_model as M
L = lambda n: ['lit', n]; V = lambda x: ['var', x]; T = lambda *a: ['tuple', *a]
def un(mode, n, seed, body): return lambda s: ['unified', mode, s, n(s) if callable(n) else n, seed, body(s) if callable(body) else body]
BIG = 2 ** 64; none = ['case', 'option', 0, ['tuple']]; E, R, A0 = (1, 0), (1, 0), (2, 1)   # entry, read/literal, turn 0 or 1
H = (1, 1); f = {'params': ['a'], 'rules': [{'patterns': [['con', 'option', 1, [['var', 'v']]]], 'body': V('v')}]}
# name, expression, result, {schedule: hand list of (work, construction)}
cases = [
 ('empty row', un('row', L(0), None, V('i')), ['tuple'], {'I': [E, R, H], 'U': [E, R, (2, 0), (1, 1)]}),
 ('one entry, seed a tuple', un('row', L(1), T(), V('carry')), ['tuple', ['tuple']],
   {'I': [E, R, (1, 1), H, A0, R, (2, 1)], 'U': [E, R, (1, 1), (2, 0), (2, 2), A0, R, (1, 0)]}),
 ('row of rows, i<2 of j<i', un('row', L(2), None, un('row', V('i'), None, V('i'))), ['tuple', ['tuple'], ['tuple', 0]],
   {'I': [E, R, H, A0, R, H, (2, 1), A0, R, H, A0, R, (2, 1), (2, 1)],
    'U': [E, R, (3, 0), (3, 3), A0, R, (2, 0), (1, 1), (1, 0), A0, R, (2, 0), (2, 2), A0, R, (1, 0), (1, 0)]}),
 ('last, width step at i=2', un('last', L(3), L(9), V('i')), 2, {s: [E, R, R, A0, R, A0, R, (3, 2), R] for s in 'IU'}),
 ('last, zero steps', un('last', L(0), L(9), V('i')), 9, {s: [E, R, R] for s in 'IU'}),
 ('wrong kind of count', un('row', T(), L(9), V('i')), none, {s: [E, (1, 1), R] for s in 'IU'}),
 ('body builds, stop inside', un('row', L(1), None, T(V('i'), V('i'))), ['tuple', ['tuple', 0, 0]],
   {'I': [E, R, H, A0, R, R, (5, 3), (2, 1)], 'U': [E, R, (2, 0), (2, 2), A0, R, R, (5, 3), (1, 0)]}),
 ('entry is a wide number', un('row', L(2), L(5), V('carry')), ['tuple', 5, 5],
   {'I': [E, R, R, H, A0, R, (4, 1), A0, R, (4, 1)], 'U': [E, R, R, (3, 0), (3, 3), A0, R, (3, 0), A0, R, (3, 0)]}),
 ('entry none is an entry', un('row', L(1), None, un('last', T(), L(0), V('i'))), ['tuple', none],
   {'I': [E, R, H, A0, (1, 1), R, (2, 1)], 'U': [E, R, (2, 0), (2, 2), A0, (1, 1), R, (1, 0)]}),
]
def plan(q, W, C):
    w = c = 0
    for k, (a, b) in enumerate(q):
        d = [max(0, w + a - W), max(0, c + b - C)]
        if any(d): return 'stop', [w, c], k, 'work' if d[0] else 'construction', [a, b], d
        w += a; c += b
    return 'return', [w, c], len(q), None, None, None
def run(cls, e, W, C):
    m = cls({'main': {'params': ['x'], 'body': e}, 'f': f}, grant=(W, C)); r = m.run(0); x = r.get('event', {})
    return (r['kind'], m.paid, m.events, r.get('axis'), x.get('request'), x.get('deficits')), r.get('result')
def sweep(cls):
    n = bad = 0; first = None; kinds = {}
    for name, e, want, qs in cases:
        for s, q in qs.items():
            W, C = map(sum, zip(*q))
            for w in range(W + 2):
                for c in range(C + 2):
                    p = plan(q, w, c); g, v = run(cls, e(s), w, c); n += 1; k = p[3] or 'return'; kinds[k] = kinds.get(k, 0) + 1
                    if g != p or p[0] == 'return' and v != want: bad += 1; first = first or (name, s, w, c, p, g, v)
    return n, bad, kinds, first
print('grants, disagreements, outcomes:', sweep(U.Unified))
for ev, dw, dc in (('row.append', -1, 0), ('for.turn', 0, -1), ('count.read', -1, 0), ('row.reserve', 0, 1)):
    class Bad(U.Unified):
        def pay(self, k, w, c, *a, **kw): return super().pay(k, w + dw * (k == ev), c + dc * (k == ev), *a, **kw)
    r = sweep(Bad); print('planted', ev, dw, dc, '-> disagreements', r[1], 'first in', r[3] and r[3][:4]); assert r[1]
for s in 'IU': print('count 2^64, grant 80/80,', s, run(U.Unified, ['unified', 'row', s, L(BIG), None, V('i')], 80, 80)[0])
print('seed fails after a wrong count:', run(U.Unified, ['unified', 'row', 'I', T(), ['call', 'f', L(0)], V('i')], 99, 99)[0])
print('two loops, body wants the OUTER index; the model has one name i:', run(U.Unified, un('row', L(2), None, un('row', L(2), None, V('i')))('I'), 99, 99)[1])
print('e3_model.py has no such loop; its `table` (count 2):', run(M.Meter, ['table', 'i', L(2), V('i')], 99, 99), ' text U: paid 16/5, 10 events')
print('  its `table`, wrong count:', run(M.Meter, ['table', 'i', T(), V('i')], 99, 99), ' text: 2/1, 2 events')
