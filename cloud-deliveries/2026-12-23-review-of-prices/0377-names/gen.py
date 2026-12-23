"""Programs: all small ones, and random ones. A tree is a tuple; ('twice', op, t) is a prim that names one child in both positions."""
import random
from functools import lru_cache
def build(d, params, bodies, pats=None):
    """bodies: trees in which a local is ('v', i): the i-th binder in scope, counted from the outermost."""
    S = {}
    def put(t, env, tail=False):
        s = 's%d' % len(S); S[s] = None; k = t[0]
        if k == 'v': a = ['local', env[t[1] % len(env)]] if env else ['literal', 'zero']
        elif k == 'lit': a = ['literal', t[1]]
        elif k == 'let': a = ['let', put(t[1], env), put(t[2], env + [d + '.' + s])]
        elif k == 'an':
            arms = [[j, put(b, env + ['%s.%s.b%d' % (d, s, i)])] for i, (j, b) in enumerate(t[2])]
            a = ['case_of', put(t[1], env), 'option', arms, put(t[3], env) if t[3] is not None else None]
        elif k == 'twice': c = put(t[2], env); a = ['prim', t[1], [c, c]]
        elif k == 'prim': a = ['prim', t[1], [put(t[2], env), put(t[3], env)]]
        elif k == 'tup': a = ['tuple', [put(x, env) for x in t[1:]]]
        elif k == 'con': a = ['case', 'option', t[1], put(t[2], env)]
        elif k == 'len': a = ['length', put(t[1], env)]
        elif k == 'get': a = ['get', put(t[1], env), put(t[2], env)]
        elif k == 'call': a = ['call', t[1], [put(x, env) for x in t[2:]]]
        S[s] = a; return s
    z = {'parameters': params, 'sites': S}
    if pats is None: z['root'] = put(bodies[0], [d + '.' + p for p in params])
    else:
        def vs(p): return [p[1]] if p[0] == 'var' else [x for q in p[3] for x in vs(q)]
        z['rules'] = [{'patterns': ps, 'body': put(b, ['%s.r%d.%s' % (d, i, x) for p in ps for x in vs(p)])} for i, (ps, b) in enumerate(zip(pats, bodies))]
    return z
@lru_cache(None)
def trees(n, env, an=True):
    """all trees with n sites (a child named twice counts once), env binders in scope; an: an analysis may stand here (B14)."""
    if n == 1: return [('v', i) for i in range(env)] + [('lit', 'zero')]
    out = []
    for i in range(1, n - 1):
        out += [('let', a, b) for a in trees(i, env) for b in trees(n - 1 - i, env + 1, an)]
        out += [('prim', 'add', a, b) for a in trees(i, env, False) for b in trees(n - 1 - i, env, False)]
        if an: out += [('an', a, ((0, b),), ('lit', 'zero')) for a in trees(i, env) for b in (trees(n - 2 - i, env + 1) if n - 2 - i > 0 else [])]
        for j in range(1, n - 1 - i):
            if an: out += [('an', a, ((0, b),), c) for a in trees(i, env) for b in trees(j, env + 1) for c in trees(n - 1 - i - j, env) if c != ('lit', 'zero')]
    out += [('twice', 'add', a) for a in trees(n - 1, env, False)]
    out += [('call', 'f', a) for a in trees(n - 1, env)]
    return out
def rtree(r, n, defs, an=True):
    """random tree of about n sites; defs: name -> number of parameters"""
    if n <= 1: return ('v', r.randrange(12)) if r.random() < .8 else ('lit', r.choice(['zero', 'one']))
    k = r.choice(['let', 'let', 'an', 'an', 'twice', 'twice', 'prim', 'tup', 'con', 'len', 'get', 'call', 'call'])
    if k == 'an' and not an: k = 'let'
    h = max(1, (n - 1) // 2)
    if k == 'let': return ('let', rtree(r, r.randint(1, h), defs), rtree(r, n - 1 - h // 2, defs, an))
    if k == 'an':
        h = max(1, (n - 1) // 3); two = r.random() < .5
        arms = [(j, rtree(r, r.randint(1, h + 1), defs)) for j in (r.sample([0, 1], 2) if two else [r.randrange(2)])]
        return ('an', rtree(r, r.randint(1, h), defs), arms, None if two and r.random() < .6 else rtree(r, h, defs))
    if k == 'twice': return ('twice', r.choice(['add', 'sub']), rtree(r, n - 1, defs, False))
    if k == 'prim': return ('prim', r.choice(['add', 'sub']), rtree(r, h, defs, False), rtree(r, h, defs, False))
    if k == 'tup': return ('tup',) + tuple(rtree(r, max(1, n // 3), defs) for _ in range(r.randint(1, 3)))
    if k == 'con': return ('con', r.randrange(2), rtree(r, n - 1, defs))
    if k == 'len': return ('len', rtree(r, n - 1, defs, False))
    if k == 'get': return ('get', rtree(r, h, defs, False), rtree(r, h, defs, False))
    f = r.choice(sorted(defs)); return ('call', f) + tuple(rtree(r, max(1, (n - 1) // defs[f]), defs) for _ in range(defs[f]))
def rprog(r, size=9):
    """main(p) by a root, f(a,b) by a root, g(x[,y]) by rules"""
    ng = r.randint(1, 2); defs = {'f': 2, 'g': ng}; out = {}
    out['main'] = build('main', ['p'], [rtree(r, r.randint(3, size), defs)])
    out['f'] = build('f', ['a', 'b'], [rtree(r, r.randint(2, size), defs)])
    pats = []
    for i in range(r.randint(1, 2)):
        ps = []
        for q in range(ng): ps.append(r.choice([['var', 'v%d' % q], ['con', 'option', r.randrange(2), [['var', 'b%d' % q]]], ['con', 'option', 0, []]]))
        pats.append(ps)
    pats.append([['var', 'v%d' % q] for q in range(ng)])
    out['g'] = build('g', ['x', 'y'][:ng], [rtree(r, r.randint(1, size), defs) for _ in pats], pats)
    return {'entry': 'main', 'definitions': out}
