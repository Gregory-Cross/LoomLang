"""Draws programs over all operations. python3 draw.py IMAGE PROFILE FIRST COUNT [nodiv]
Each program: large grants; L = largest and one less; a small L; small W; small C; planned stops at the three boundaries, each again with L = largest and one less."""
import random, sys, collections; sys.dont_write_bytecode = True
from note import document; from count import count; from image import same
S = lambda j, v: ('#', 'option', j, v)
OLD = ['add', 'sub', 'cmp']; NEW = ['mul', 'divmod', 'divmod', 'shl', 'shr', 'and', 'or', 'xor']
def draw(seed, new=True):
    r = random.Random(seed); names = ['f', 'g', 'h'][:r.randint(1, 3)]; ar = {n: r.randint(1, 3) for n in names}; ids = iter(range(10**6)); new = NEW if new else []
    var = lambda: 'v%d' % next(ids)
    num = lambda: r.choice([0, 0, 1, 1, 2, 3, 5, 7, 12, 40, 255, 1000, r.getrandbits(40)])
    def lit():
        return ('lit', num() if r.random() < .75 else r.choice([(), (3, 1), (1, (0, 9)), S(1, 4), S(0, ()), S(1, S(1, 6))]))
    def atom(env): return ('x', r.choice(env)) if env and r.random() < .7 else lit()
    # names that begin with n hold numbers: first parameters, and lets of a number
    def number(env, k):
        ns = [v for v in env if v[0] == 'n']; c = r.random()
        if k <= 0 or c < .3: return ('x', r.choice(ns)) if ns and r.random() < .7 else ('lit', num())
        if c < .4: return ('get', ('prim', 'divmod', number(env, k - 1), number(env, k - 1)) if new else ('tuple', [number(env, k - 1), number(env, k - 1)]), ('lit', r.randint(0, 1)))
        if c < .5: n = 'n%d' % next(ids); return ('let', n, number(env, k - 1), number(env + [n], k - 1))
        op = r.choice([o for o in OLD + new if o not in ('cmp', 'divmod')])
        if op in ('shl', 'shr') and r.random() < .8: return ('prim', op, number(env, k - 1), ('lit', r.choice([0, 1, 2, 3, 6, 9])))
        a = number(env, k - 1); return ('twice', op, a) if r.random() < .2 else ('prim', op, a, number(env, k - 1))
    def args(d, env, k): return [number(env, k)] + [ex(env, k) for _ in range(ar[d] - 1)]
    def prim(env, k):
        op = r.choice(OLD + new); op = 'compare' if op == 'cmp' else op
        if op in ('shl', 'shr') and r.random() < .8: return ('prim', op, ex(env, k, True), ('lit', r.choice([0, 1, 2, 3, 6, 9])))
        good = r.random() < .75; one = lambda: number(env, k) if good else ex(env, k, True)
        a = one(); return ('twice', op, a) if r.random() < .25 else ('prim', op, a, one())
    def ex(env, k, operand=False, me=None):            # operand: no analysis may end here; me: the definition, if this is its last place
        c = r.random()
        if k <= 0 or c < .12: return atom(env)
        k -= 1
        if c < .26: n = var(); return ('let', n, ex(env, k), ex(env + [n], k, operand, me))
        if c < .38: return ('tuple', [ex(env, k - 1) for _ in range(r.randint(0, 3))])
        if c < .44: return ('case', r.choice(['option', 'truth']), r.randint(0, 1), ex(env, k))
        if c < .64: return prim(env, k)
        if c < .67: return ('length', ex(env, k, True))
        if c < .75: return ('get', ex(env, k, True), ('lit', r.randint(0, 2)))
        if c < .87 or operand: d = me if me and r.random() < .5 else r.choice(names); return ('call', d, args(d, env, k - 1))
        a, b = var(), var()
        if r.random() < .5:
            arms = [(1, a, ex(env + [a], k, False, me)), (0, b, ex(env + [b], k, False, me))]
            both = r.random() < .5; return ('of', ex(env, k), 'option', arms if both else arms[:1], None if both else ex(env, k, False, me))
        return ('of', ('prim', 'compare', ex(env, 1, True), lit()), 'order', [(r.randint(0, 2), a, ex(env + [a], k, False, me))], ex(env, k, False, me))
    defs = {}
    for d in names:
        ps = ['n%d' % next(ids)] + [var() for _ in range(ar[d] - 1)]; c = r.random()
        if c < .35:                                    # counts down, by a jump, a waiting call or a shared operand
            n = ('x', ps[0]); step = [r.choice([('prim', 'sub', n, ('lit', 1)), ('prim', 'shr', n, ('lit', 1)), ('get', ('prim', 'divmod', n, ('lit', 3)), ('lit', 0))] if new else [('prim', 'sub', n, ('lit', 1))])] + [ex(ps, 2) for _ in ps[1:]]
            call = ('call', d, step); q = r.random(); m = var()
            if q < .2: call = ('let', m, call, ex(ps + [m], 1))
            elif q < .4: call = ('prim', r.choice(['add', 'and', 'xor'] if new else ['add']), ('x', ps[-1]), call)
            elif q < .5: call = ('twice', 'add', call)
            defs[d] = (ps, ('of', ('prim', 'compare', n, ('lit', 0)), 'order', [(1, var(), ex(ps, 2))], call))
        elif c < .62:
            rules = []
            for i in range(r.randint(1, 3)):
                env = []
                def pat(z):
                    q = r.random()
                    if q < .5 or z > 1: n = var(); env.append(n); return n
                    return ('option', r.randint(0, 1), None if q > .92 else pat(z + 1))
                p = [pat(0) for _ in ps]; rules.append((p, ex(env, 3, False, d)))
            if r.random() < .75: env = [var() for _ in ps]; rules.append((env, ex(env, 3, False, d)))
            defs[d] = ('rules', rules)
        else: defs[d] = (ps, ex(ps, 4, False, d))
    X = r.choice([0, 1, 2, 3, 4, 6, 12, 1000, 1000, 12, S(1, S(1, 2)), (1, 2), S(0, ())]); env = ['x', 'm']; defs['main'] = (['x'], ('let', 'm', ex(['x'], 3), ('tuple', [('call', n, args(n, env, 2)) for n in names])))
    if r.random() < .3: defs['main'] = (['x'], ex(['x'], 4))
    return defs, X

def main(img, profile, first, n, new=True, quiet=False, stop_at=None, limit=450):
    ends = collections.Counter(); kinds = collections.Counter(); bad = []; tally = collections.Counter(); big = 10**5
    def one(seed, defs, x, grant, sched=None):
        d = document(defs, x, grant, profile, sched); m = count(d); i, off = same(d, img, m); tally['runs'] += 1; tally['checks'] += len(m.checks); ends[m.end if not sched or m.end != 'planned' else 'planned ' + sched['after']] += 1; kinds.update(m.kinds)
        if off: bad.append((seed, grant, sched, off, i.get('why', ''))); (quiet or print('DIFFER', bad[-1], flush=True))
        return m
    for seed in range(first, first + n):
        if stop_at and len(bad) >= stop_at: break
        r = random.Random(seed * 7 + 1); defs, x = draw(seed, new); G = {'W': limit, 'C': big, 'L': big}; m = one(seed, defs, x, G); P = m.largest
        for L in {P, P - 1, r.randint(0, P)}:
            k = one(seed, defs, x, {**G, 'L': L})
            if (L >= P) != (k.end == m.end and k.checks == m.checks and k.largest == P): bad.append((seed, L, 'A-f.1')); print('DIFFER', bad[-1])
        one(seed, defs, x, {**G, 'W': r.randint(0, m.w + 1)}); one(seed, defs, x, {**G, 'C': r.randint(0, m.c)}); one(seed, defs, x, {'W': r.randint(m.w // 2, m.w + 9), 'C': r.randint(m.c // 2, m.c + 3), 'L': r.randint(P // 2, P + 2)})
        places = sorted(m.visits.items())
        for after in ('before-quote', 'hold', 'commit'):
            (d, s), v = r.choice(places); sc = {'selection': [d, s if s != 'entry' else 'entry', r.randint(1, v)], 'after': after, 'cause': 'test'}
            if s == 'entry': continue
            k = one(seed, defs, x, G, sc)
            for L in (k.largest, k.largest - 1):
                if L < 0: continue
                q = one(seed, defs, x, {**G, 'L': L}, sc)
                if (L == k.largest) != (q.end == k.end and q.checks == k.checks): bad.append((seed, L, sc, 'A-f.1')); print('DIFFER', bad[-1])
    if not quiet: print('programs %d-%d' % (first, first + n - 1), 'differences', len(bad), dict(tally)); print(' ends', dict(ends)); print(' events', dict(kinds.most_common()))
    return bad, tally, ends
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), 'nodiv' not in sys.argv)
