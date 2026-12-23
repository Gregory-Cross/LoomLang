"""ops.py DELIVERY EVALUATOR [fault]: the operations against plain Python lists, dicts and sets, with PERSISTENT use: every step starts from any older version.
Each result's content, my own invariant and the untouched old version are compared. Then invalid arguments. fault: the content of one equal-key step is wrong
(the program's rotation arm takes the other grandchild)."""
import sys, os, random, bisect; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from m import *; import certs_pred as K
D, EV = sys.argv[1:3]; SEED = 427427
def ul(x):
    r = []
    while x: r.append(x[0]); x = x[1]
    return r
def ln(xs):
    r = ()
    for x in reversed(xs): r = (x, r)
    return r
def items(h): return [] if h == () else items(h[3]) + [(h[0], h[1])] + items(h[4])
def main():
    P = {f[:-5]: load(D, f[:-5]) for f in sorted(os.listdir(D + '/PROGRAMS'))}; run = lambda o, *a: P[o].run(*a)[0]
    if 'fault' in sys.argv:
        s = P['map_insert'].defs['rotate_l']['sites']; j = [k for k, z in s.items() if z[0] == 'literal' and P['map_insert'].lit(z[1]) == 3][0]; s[j][1] = [z[1] for z in s.values() if z[0] == 'literal' and P['map_insert'].lit(z[1]) == 4][0]; P['map_insert'] = Prog(P['map_insert'].doc)
    n = {}; bad = {}; sizes = 0
    def eq(what, a, b): n[what] = n.get(what, 0) + 1; bad[what] = bad.get(what, 0) + (a != b)
    for seq in range(240):
        g = random.Random(SEED + seq); w = [3, 12, 200, 1 << 64, 1 << 300][seq % 5]; key = lambda: g.randrange(w); old = lambda v: v[-1] if g.random() < .8 else g.choice(v)
        q, h, m, s = [(((), ()), [])], [((), [])], [((), {})], [((), set())]
        for _ in range(60):
            k = key(); o = g.randrange(11)
            if o < 2: a, b = old(q); v = g.choice([k, (), (k,), ((), k)]); r = run('queue_push', a, v); q.append((r, b + [v])); eq('push', ul(r[0]) + ul(r[1])[::-1], b + [v]); eq('queue shape', K.isq(r), True)
            elif o == 2:
                a, b = old(q); r = run('queue_pop', a)
                if b: eq('pop', (r[0], ul(r[1][0]) + ul(r[1][1])[::-1]), (b[0], b[1:])); q.append((r[1], b[1:])); eq('queue shape', K.isq(r[1]), True)
                else: eq('pop of empty', r, ())
            elif o < 5: a, b = old(h); r = run('heap_push', a, k); b = sorted(b + [k]); h.append((r, b)); eq('heap push', sorted(K.keys(r, 2)), b); eq('heap shape', K.ish(r), True); eq('min', run('heap_min', r), (b[0],))
            elif o == 5:
                a, b = old(h); r = run('heap_pop', a)
                if b: eq('heap pop', (r[0], sorted(K.keys(r[1], 2))), (b[0], b[1:])); h.append((r[1], b[1:])); eq('heap shape', K.ish(r[1]), True)
                else: eq('heap pop of empty', (r, run('heap_min', a)), ((), ()))
            elif o == 6: (a, b), (c, d) = g.choice(h), g.choice(h); r = run('heap_meld', a, c) if len(b) + len(d) < 90 else a; eq('meld', sorted(K.keys(r, 2)), sorted(b + d) if r is not a else b); eq('heap shape', K.ish(r), True); h.append((r, sorted(b + d) if r is not a else b))
            elif o < 9:
                a, b = old(m); v = g.choice([k, (), (1, 2)]); r = run('map_insert', a, k, v); b = {**b, k: v}; m.append((r, b)); eq('insert', items(r), sorted(b.items(), key=lambda t: t[0])); eq('map shape', K.ism(r), True)
                for x in [key(), g.choice(list(b))]: eq('get', run('map_get', r, x), (b[x],) if x in b else ())
            else:
                a, b = old(s); r = run('set_add', a, k); b = b | {k}; s.append((r, b)); eq('add', items(r), [(x, 1) for x in sorted(b)]); eq('set shape', K.iss(r), True); x = key(); eq('has', run('set_has', r, x), int(x in b)); eq('has nothing', run('set_has', (), x), 0)
        for v, b in q: eq('old queues at the end', ul(v[0]) + ul(v[1])[::-1], b)
        for v, b in h: eq('old heaps at the end', sorted(K.keys(v, 2)), b)
        for v, b in m: eq('old maps at the end', items(v), sorted(b.items(), key=lambda t: t[0]))
        a, b = m[-1]; xs = [key() % 30 for _ in range(g.randrange(40))]; c = {}
        for x in xs: c[x] = c.get(x, 0) + 1
        eq('count', items(run('count_list', ln(xs), ())), sorted(c.items())); eq('count by list', dict(ul(run('assoc_count', ln(xs), ()))), c)
    for z in range(40): t = [(i, i) for i in range(z)]; eq('chain', items(run('chain_shortest', z)), t); eq('direct chain', items(run('direct_chain', z)), t)
    print('seed', SEED, '| 240 sequences of 60 steps, any older version may be the start | compared, wrong:'); print(' ', '; '.join('%s %d, %d' % (k, n[k], bad[k]) for k in n))
    if 'fault' in sys.argv: return
    L = (4, 9, 1, (), ()); print('arguments outside the stated domain, on the evaluator (my reader beside it):')
    for i, (o, a, c) in enumerate([('heap_push', ((), (7,)), 'heap_ok'), ('map_insert', ((), (7,), 1), 'map_ok'), ('set_add', ((), ()), 'set_ok'), ('map_insert', (L, (7,), 1), 'map_ok'), ('heap_push', ((4, 1, (), ()), ()), 'heap_ok'), ('count_list', (((7,), ()), ()), 'map_ok'),
            ('count_list', (((7,), ((7,), ())), ()), 'map_ok'), ('count_list', ((4, ()), (4, (), 1, (), ())), 'map_ok'), ('queue_push', ((), 5), 'queue_ok'), ('queue_push', (((), (1, ())), 2), 'queue_ok'), ('queue_pop', (((), (1, ())),), None), ('queue_pop', ((1, ()),), None),
            ('heap_pop', ((5, 1, (4, 1, (), ()), ()),), None), ('heap_push', ((3, 9, (4, 1, (), ()), (5, 1, (), ())), 1), 'heap_ok'), ('map_get', ((5, 0, 2, (), (3, 8, 1, (), ())), 3), None), ('map_get', (L, (4,)), None), ('map_insert', ((5, 0, 9, (), ()), 6, 1), 'map_ok')]):
        v, c_ = P[o].run(*a); r = native(EV, start(P[o].doc, a, *c_[:2], 'i%d' % i), 'i%d' % i); t = lambda v: show(v).replace('none', 'option.0(⟨⟩)'); same = r[0] == 0 and r[1] == t(v) and r[2] == c_
        k = '' if c is None or v is NONE else '| checker says ' + t(P[c].run(v)[0]); print('  %s(%s) -> %s %s %s' % (o, ', '.join(map(show, a)), r[1], k, '' if same else 'DIFFERS FROM MY READER %s %s' % (r[:3], c_)))
big(main)
