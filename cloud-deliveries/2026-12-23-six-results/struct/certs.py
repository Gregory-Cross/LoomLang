"""certs.py DELIVERY EVALUATOR [fault]: the four checkers against predicates written here from the words of PROOFS.md, not from the programs.
Exhaustive part A: every value with at most S nodes (atoms 0,1; tuples of 0..6 fields). Part B: every node over a pool of children, bad ones included.
Part C: one place of a valid larger structure replaced (seeded). Both directions are counted: accepted, refused.
fault: queue_ok without the canonical test, heap_ok without the key order, map_ok without the lower bound, set_ok without the value test."""
import sys, os, random, itertools, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from m import *
D, EV = sys.argv[1:3]
from certs_pred import *
TRUE = dict(queue_ok=isq, heap_ok=ish, map_ok=ism, set_ok=iss)
def paths(x, p=()):
    yield p
    if type(x) is tuple:
        for i, y in enumerate(x): yield from paths(y, p + (i,))
def at(x, p):
    for i in p: x = x[i]
    return x
def put(x, p, v): return v if not p else x[:p[0]] + (put(x[p[0]], p[1:], v),) + x[p[0] + 1:]
def main():
    P = {n: load(D, n) for n in list(TRUE) + ['queue_push', 'queue_pop', 'heap_push', 'heap_pop', 'map_insert', 'set_add']}
    if 'fault' in sys.argv:
        def blunt(n, f, callee=None):  # f becomes the constant 1
            s = P[n].defs[f]['sites']; P[n].defs[f]['root'] = 'z'; s['z'] = ['literal', 'one']; P[n] = Prog(P[n].doc)
        blunt('map_ok', 'bound_lo'); blunt('set_ok', 'set_values')
        for z in P['queue_ok'].defs['queue_ok']['sites'].values():  # both arms 0/1 of the last analysis
            if z[0] == 'literal' and z[1] == 'zero': z[1] = 'one'
        s = P['heap_ok'].defs['heap_child_ok']['sites']
        for k, z in s.items():
            if z[0] == 'local' and z[1] == 'heap_child_ok.k': s[k] = ['literal', 'zero']
        for n in ('queue_ok', 'heap_ok'): P[n] = Prog(P[n].doc)
    tally = {}; bad = []
    def test(part, n, x):
        v, _ = P[n].run(x); a, b = type(v) is int and v == 1, bool(TRUE[n](x)); t = tally.setdefault((part, n), [0, 0, 0, 0, 0]); t[2 * a + b] += 1; t[4] += type(v) is not int
        if a != b and len(bad) < 8: bad.append((n, 'accepted wrong' if a else 'refused right', show(x)[:200]))
    # A
    by = {1: [0, 1, ()]}
    def seqs(total, j):
        if j == 0:
            if total == 0: yield ()
            return
        for s in range(1, total - j + 2):
            for x in by[s]:
                for r in seqs(total - s, j - 1): yield (x,) + r
    for s in range(2, 8): by[s] = [t for j in range(1, 7) for t in seqs(s - 1, j)]
    for s in by:
        for x in by[s]:
            for n in TRUE: test('A', n, x)
    # B
    at_ = [0, 1, 2, ()]; bads = [1, (0,), (0, 0), (0, 0, 0, 0, 0, 0)]
    h1 = [(k, r, l, u) for k in at_ for r in at_ for l in [(), 1] for u in [(), 1]]
    good = [h for h in h1 if ish(h)]; h2 = [(k, r, l, u) for k in (0, 1, 2) for r in (0, 1, 2, 3) for l in [()] + good + h1[::7] for u in [()] + good + h1[::7]]
    for h in h1 + h2: test('B', 'heap_ok', h)
    g2 = [h for h in h2 if ish(h)]; rnd = random.Random(427); c = [()] + g2 + rnd.sample(h2, 60)
    for k in (0, 1, 2):
        for r in (1, 2, 3):
            for l in c:
                for u in c: test('B', 'heap_ok', (k, r, l, u))
    K = range(5); m1 = [(k, 1, t, (), ()) for k in K for t in (0, 1, 2)]; V = [(k, 1, 1, (), ()) for k in K]
    m2 = [(k, 1, t, l, u) for k in K for t in (1, 2, 3) for l in [()] + m1 + bads for u in [()] + m1 + bads]
    for h in m1 + m2: test('B', 'map_ok', h); test('B', 'set_ok', h)
    g2 = [h for h in m2 if ism(h)]; near = [(k, 1, 2, l, u) for k in K for l in [()] + V for u in [()] + V if (l, u) != ((), ())]
    for k in K:   # height three: every local order is possible, so a breach of an ancestor's bound occurs often
        for l in [()] + near:
            for u in [()] + near[::3] + V: test('B', 'map_ok', (k, 1, 1 + max(tall(l), tall(u)), l, u))
    for l in near:  # and the mirror image
        for k in K:
            for u in near[::4]: test('B', 'map_ok', (k, 1, 3, u, l))
    F = [()]
    for _ in range(4): F = F + [(v, t) for v in (0, ()) for t in F[-6:]] + [1, (0, 1), (0, (), 0)]
    F = list(dict.fromkeys(F))
    for a in F:
        for b in F: test('B', 'queue_ok', (a, b))
    # C
    for r in range(260):
        q, h, m, s = ((), ()), (), (), (); w = rnd.choice([5, 40, 1 << 70])
        for i in range(rnd.randrange(1, 40)):
            k = rnd.randrange(w); q = P['queue_push'].run(q, k)[0]; h = P['heap_push'].run(h, k)[0]; m = P['map_insert'].run(m, k, rnd.choice([i, (), (1,)]))[0]; s = P['set_add'].run(s, k)[0]
            if rnd.random() < .3: q = P['queue_pop'].run(q)[0][1]; h = P['heap_pop'].run(h)[0][1]
        for n, x in ('queue_ok', q), ('heap_ok', h), ('map_ok', m), ('set_ok', s):
            test('C whole', n, x); ps = list(paths(x))
            for p in rnd.choices(ps, k=25):
                o = at(x, p); test('C place', n, put(x, p, rnd.choice([0, 1, 2, (), (1,), o + 1 if N(o) else o[::-1], at(x, rnd.choice(ps)), max(0, o - 1) if N(o) else 7])))
    print('part checker | refused wrong | REFUSED RIGHT | ACCEPTED WRONG | accepted right | of the refusals, not a number')
    for k in sorted(tally): t = tally[k]; print(*k, '|', *t[:4], '|', t[4])
    print('disagreements shown:', bad or 'none')
    # bad shapes on the evaluator, answer and price beside my reader
    L = lambda k, v=1: (k, v, 1, (), ()); deep = (5, 1, 3, (2, 1, 2, L(1), L(6)), (8, 1, 2, (), L(9)))
    ex = [('map_ok', deep, 'key 6 deep on the left of 5'), ('map_ok', (5, 1, 3, (2, 1, 2, L(1), L(5)), (8, 1, 2, (), L(9))), 'equal key deep'), ('set_ok', (2, (1,), 1, (), ()), 'value <1>'),
          ('heap_ok', (3, 2, (4, 2, (5, 1, (), ()), (2, 1, (), ())), (3, 1, (), ())), 'key 2 two levels under 3'), ('heap_ok', (3, 2, (4, 2, (5, 1, (), ()), ()), (3, 1, (), ())), 'false rank deep'),
          ('queue_ok', ((1, (2, 3)), ()), 'list ends in 3'), ('queue_ok', (1, ()), 'a number for the front'), ('queue_ok', 7, 'a number'), ('queue_ok', ((), (), ()), 'three fields'), ('map_ok', (((),), 9, 1, (), ()), 'tuple for key'),
          ('map_ok', (1, 9, (), (), ()), 'tuple for height'), ('heap_ok', (((),), 1, (), ()), 'tuple for key'), ('heap_ok', ((), ()), 'two fields'), ('set_ok', (2, 1, 1, (), 4), 'number for a child')]
    ok = 0
    for i, (n, x, why) in enumerate(ex):
        v, c = P[n].run(x); r = native(EV, start(P[n].doc, (x,), c[0], c[1], 'b%d' % i), 'b%d' % i); none = 'option.0(⟨⟩)'
        g = r[0] == 0 and r[2] == c and r[1] == (none if v is NONE else show(v)); ok += g and v != 1; print(' ', n, why, '->', r[1], *r[2], '' if g and v != 1 else 'DIFFERS')
    print('bad shapes on the evaluator: %d of %d refused, with my value and price' % (ok, len(ex)))
big(main)
