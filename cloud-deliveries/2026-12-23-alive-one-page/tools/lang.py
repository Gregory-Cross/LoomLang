"""Short notation -> start document of edition 3 (or a4-live with L). Also the ten programs of TEN.md and the draw.
An expression is a tuple: ('x',name) ('lit',value) ('let',name,e,body) ('call',def,e..) ('tuple',e..) ('case',choice,j,e)
('of',subject,choice,[(j,name,body)..],else|None) ('add'|'sub'|'compare',a,b|None) ('length',e) ('get',e,e).
In add, sub and compare b=None means: the same site in both positions. A definition is (params, body) or
([number of params], [([patterns], body)..]) with patterns 'v' or (choice, j, pattern|None)."""
import json, random

def value(v, pool):
    "v: int, tuple (a Loom tuple) or ('#',choice,count,j,v). Returns its label."
    if isinstance(v, int): lab, w = 'n%d' % v, v
    elif v and v[0] == '#': c = value(v[4], pool); lab = '%s%d.%s' % (v[1], v[3], c); w = ['case', v[1], v[2], v[3], c]
    else: f = [value(x, pool) for x in v]; lab = 't(' + ' '.join(f) + ')'; w = ['tuple', f]
    pool[lab] = w; return lab
some = lambda v: ('#', 'option', 2, 1, v)
NONE = ('#', 'option', 2, 0, ())

def doc(defs, arg, grant, sched=None, profile='a4-live', name='p'):
    pool = {}; value(NONE, pool); inp = value(arg, pool); out = {}
    for d, z in defs.items():
        sites, n = {}, [0]
        def go(e, env):
            s = 's%d' % n[0]; n[0] += 1; t = e[0]
            if t == 'x': sites[s] = ['local', env[e[1]]]
            elif t == 'lit': sites[s] = ['literal', value(e[1], pool)]
            elif t == 'let': sites[s] = None; a = go(e[2], env); sites[s] = ['let', a, go(e[3], {**env, e[1]: '%s.%s' % (d, s)})]
            elif t == 'call': sites[s] = ['call', e[1], [go(x, env) for x in e[2:]]]
            elif t == 'tuple': sites[s] = ['tuple', [go(x, env) for x in e[1:]]]
            elif t == 'case': sites[s] = ['case', e[1], e[2], go(e[3], env)]
            elif t == 'length': sites[s] = ['length', go(e[1], env)]
            elif t == 'get': sites[s] = ['get', go(e[1], env), go(e[2], env)]
            elif t == 'of':
                a = go(e[1], env)
                arms = [[j, go(b, {**env, x: '%s.%s.b%d' % (d, s, i)})] for i, (j, x, b) in enumerate(e[3])]
                sites[s] = ['case_of', a, e[2], arms, go(e[4], env) if e[4] else None]
            else: a = go(e[1], env); sites[s] = ['prim', t, [a, a if e[2] is None else go(e[2], env)]]
            return s
        if isinstance(z[1], list):
            ps = ['p%d' % i for i in range(z[0][0])]; rules = []
            for r, (pats, body) in enumerate(z[1]):
                env = {}
                def pat(p):
                    if isinstance(p, str): env[p] = '%s.r%d.%s' % (d, r, p); return ['var', p]
                    return ['con', p[0], p[1], [] if p[2] is None else [pat(p[2])]]
                q = [pat(p) for p in pats]; rules.append({'patterns': q, 'body': go(body, env)})
            out[d] = {'parameters': ps, 'rules': rules, 'sites': sites}
        else:
            out[d] = {'parameters': list(z[0]), 'root': go(z[1], {p: '%s.%s' % (d, p) for p in z[0]}), 'sites': sites}
    return {'batch': 'b', 'start': name, 'context': {'admission': 'A0', 'admission_map': 'M0', 'build': 'B0',
        'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': profile}, 'export': 'b', 'program': 'P0',
        'schedule': sched or 'no-external-interruption', 'scope': 'serial-root'},
        'pool': pool, 'admissions': {'input': inp}, 'offered': ['input'], 'grant': grant, 'declarations': [],
        'program': {'entry': 'main', 'definitions': out}, 'selection': ['main', 'entry', 1], 'builtin_pool': []}

X = lambda n: ('x', n)
L = lambda v: ('lit', v)
x = X('x')
inc = ('add', x, L(1))
TEN = {
 'P1': ({'main': (['x'], ('add', x, x))}, 3),
 'P2': ({'main': (['x'], ('let', 'a', ('tuple', x, x, x), ('let', 'b', ('length', X('a')), ('add', X('b'), X('b')))))}, 3),
 'P3': ({'main': (['x'], ('tuple', ('call', 'f', x), x)), 'f': (['y'], ('add', X('y'), L(1)))}, 3),
 'P4': ({'main': (['x'], ('call', 'loop', x, L(0))),
         'loop': (['n', 's'], ('of', ('compare', X('n'), L(0)), 'order', [(1, 'b', X('s'))],
                  ('call', 'loop', ('sub', X('n'), L(1)), ('add', X('s'), X('n')))))}, 2),
 'P5': ({'main': (['x'], ('call', 'down', x)),
         'down': ([1], [([('option', 1, 'v')], ('let', 'r', ('call', 'down', X('v')), X('r'))), (['w'], X('w'))])}, some(some(7))),
 'P6': ({'main': (['x'], ('let', 'c', ('get', ('tuple', inc, x), L(0)), ('add', X('c'), X('c'))))}, 3),
 'P7': ({'main': (['x'], ('tuple', inc, inc))}, 3),
 'P8': ({'main': (['x'], ('call', 'g', inc, x)), 'g': ([2], [([('option', 1, 'v'), 'w'], X('w'))])}, 3),
 'P9': ({'main': (['x'], ('of', ('case', 'option', 1, inc), 'option', [(1, 'b', ('add', X('b'), x))], x))}, 3),
 'P10': ({'main': (['x'], ('call', 'g', x, ('tuple', x, x))),
          'g': (['n', 't'], ('of', ('compare', X('n'), L(0)), 'order', [(1, 'b', X('t'))],
                ('let', 'u', ('tuple', X('t'), X('t'), X('n')),
                 ('let', 'r', ('call', 'g', ('sub', X('n'), L(1)), X('u')), ('get', X('r'), L(0))))))}, 1),
}

def draw(seed):
    "One drawn program: definitions, input. Every form, rules, jumps, calls that wait, shared operands, wrong kinds."
    r = random.Random(seed); defs = {}; names = ['f', 'g', 'h'][:r.randint(1, 3)]
    arity = {d: r.randint(1, 3) for d in names}; count = [0]
    def fresh(): count[0] += 1; return 'v%d' % count[0]
    def lit(): return L(r.choice([0, 1, 1, 2, 5, 9, 40, (), (3, 1), some(4), NONE]))
    def ex(env, k, operand=False, me=None):
        c = r.random()
        if k <= 0 or c < .16: return X(r.choice(env)) if env and r.random() < .75 else lit()
        k -= 1
        if c < .30: return ('let', *(lambda n: (n, ex(env, k), ex(env + [n], k, operand, me)))(fresh()))
        if c < .42: return ('tuple', *[ex(env, k - 1) for _ in range(r.randint(0, 3))])
        if c < .49: return ('case', 'option', r.randint(0, 1), ex(env, k))
        if c < .64:
            op = r.choice(['add', 'add', 'sub', 'compare'])
            return (op, ex(env, k, True), None if r.random() < .3 else ex(env, k, True))
        if c < .69: return ('length', ex(env, k, True))
        if c < .75: return ('get', ex(env, k, True), L(r.randint(0, 2)))
        if c < .87 or operand:
            d = me if me and r.random() < .6 else r.choice(names)
            return ('call', d, *[ex(env, k - 1) for _ in range(arity[d])])
        return test(env, k, me)
    def test(env, k, me):
        if r.random() < .5:
            a, b = fresh(), fresh(); s = X(r.choice(env)) if env and r.random() < .6 else ex(env, k)
            arms = [(1, a, ex(env + [a], k, False, me))]
            if r.random() < .5: return ('of', s, 'option', arms + [(0, b, ex(env + [b], k, False, me))], None)
            return ('of', s, 'option', arms, ex(env, k, False, me))
        a = fresh()
        return ('of', ('compare', ex(env, 1, True), L(r.randint(0, 3))), 'order', [(r.randint(0, 2), a, ex(env + [a], k, False, me))], ex(env, k, False, me))
    for d in names:
        ps = [fresh() for _ in range(arity[d])]; c = r.random()
        if c < .3:                                   # a loop that ends: the first parameter counts down
            step = [('sub', X(ps[0]), L(1))] + [ex(ps, 2) for _ in ps[1:]]; call = ('call', d, *step)
            if r.random() < .4: n = fresh(); call = r.choice([('let', n, call, ex(ps + [n], 1)), ('tuple', X(ps[-1]), call), ('let', n, ex(ps, 2), call)])
            defs[d] = (ps, ('of', ('compare', X(ps[0]), L(0)), 'order', [(2, fresh(), call)], ex(ps, 2)))
        elif c < .6:
            rules = []
            for _ in range(r.randint(1, 3)):
                env = []
                def pat(depth):
                    q = r.random()
                    if q < .55 or depth > 2: n = fresh(); env.append(n); return n
                    return ('option', r.randint(0, 1), None if q > .92 else pat(depth + 1))
                pats = [pat(0) for _ in ps]; rules.append((pats, ex(env, 3, False, d)))
            if r.random() < .8: env = [fresh() for _ in ps]; rules.append((env, ex(env, 3, False, d)))
            defs[d] = ([len(ps)], rules)
        else: defs[d] = (ps, ex(ps, 4, False, d))
    defs['main'] = (['x'], ex(['x'], 4))
    if names: defs['main'] = (['x'], ('let', 'm', defs['main'][1], ('call', names[0], *[r.choice([x, X('m'), x, ('tuple', x, X('m')), ('case', 'option', 1, X('m'))]) for _ in range(arity[names[0]])])))
    return defs, r.choice([0, 1, 2, 3, 4, 6, 12, some(some(some(2))), some(()), (1, 2), NONE])
