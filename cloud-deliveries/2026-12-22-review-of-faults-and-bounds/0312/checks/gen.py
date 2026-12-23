"""Own random starts for 0312: compound inputs, unions of shapes, nested rule heads, structural and mutual recursion."""
import random
CH = {'a': 2, 'b': 3, 'c': 2, 'option': 2, 'order': 3}      # c is a chain: c.0(⟨⟩) | c.1(v)
def rnat(r): return r.choice([0, 0, 1, 1, 2, 3, r.randrange(8), r.randrange(64), r.getrandbits(r.choice([9, 17, 40])), 7, 8])
U = ('t', ())
def rval(r, d=3):
    k = r.random()
    if d == 0 or k < .25: return rnat(r)
    if k < .33: return U
    if k < .6:
        n = r.randrange(1, 4); f = [rval(r, d-1) for _ in range(n)]
        if r.random() < .3: f[-1] = f[0]
        return ('t', tuple(f))
    if k < .8: c = r.choice(['a', 'b', 'option']); return ('c', c, r.randrange(CH[c]), rval(r, d-1) if r.random() < .7 else U)
    return chain(r, r.randrange(4))
def chain(r, n):
    v = ('c', 'c', 0, U)
    for _ in range(n): v = ('c', 'c', 1, ('t', (rnat(r), v)))
    return v
class Doc:
    def __init__(s, r):
        s.r = r; s.pool = {}; s.lab = {}; s.defs = {}; s.label(U); s.label(('c', 'option', 0, U)); s.budget = 60
    def label(s, v):
        if v in s.lab: return s.lab[v]
        e = v if type(v) is int else ['tuple', [s.label(x) for x in v[1]]] if v[0] == 't' else ['case', v[1], CH[v[1]], v[2], s.label(v[3])]
        l = 'k%d' % len(s.pool); s.pool[l] = e; s.lab[v] = l; return l
    def site(s, d, n):
        S = s.defs[d]['sites']; k = 's%d' % len(S); S[k] = n; return k
    def reserve(s, d): return s.site(d, None)
    # env: list of binder names. calls: list of (name, arity, guard) one may call. an: may the expression be an analysis (B14)
    def ex(s, d, env, calls, depth, an=True):
        r = s.r; s.budget -= 1
        if depth <= 0 or s.budget < 0 or r.random() < .1:
            if env and r.random() < .72: return s.site(d, ['local', r.choice(env)])
            return s.site(d, ['literal', s.label(rval(r, 2) if r.random() < .35 else rnat(r))])
        q = lambda a=True: s.ex(d, env, calls, depth-1, a)
        k = r.choices(['prim', 'get', 'length', 'tuple', 'case', 'let', 'case_of', 'call', 'twice'], [20, 14, 5, 12, 10, 9, 18 if an else 0, 16 if calls else 0, 5])[0]
        if k == 'prim': a = q(False); return s.site(d, ['prim', r.choice(['add', 'sub', 'compare']), [a, q(False)]])
        if k == 'twice': a = q(False); return s.site(d, ['prim', r.choice(['add', 'sub', 'compare']), [a, a]])
        if k == 'get':
            a = q(False); return s.site(d, ['get', a, q(False) if r.random() < .4 else s.site(d, ['literal', s.label(r.choice([0, 0, 1, 1, 2, 3]))])])
        if k == 'length': return s.site(d, ['length', q(False)])
        if k == 'tuple': return s.site(d, ['tuple', [q() for _ in range(r.randrange(4))]])
        if k == 'case': c = r.choice(['a', 'b', 'c', 'option']); return s.site(d, ['case', c, r.randrange(CH[c]), q()])
        if k == 'call': f, n = r.choice(calls); return s.site(d, ['call', f, [q() for _ in range(n)]])
        if k == 'let':
            me = s.reserve(d); a = q(); s.defs[d]['sites'][me] = ['let', a, s.ex(d, env+[d+'.'+me], calls, depth-1, an)]; return me
        me = s.reserve(d); c = r.choice(['a', 'b', 'c', 'option', 'option', 'order']); a = q()
        js = r.sample(range(CH[c]), r.randrange(CH[c]+1)); arms = [[j, s.ex(d, env+['%s.%s.b%d' % (d, me, i)], calls, depth-1)] for i, j in enumerate(js)]
        el = q() if len(js) < CH[c] or r.random() < .2 else None
        s.defs[d]['sites'][me] = ['case_of', a, c, arms, el]; return me
    def pat(s, names, depth=2):
        r = s.r
        if depth == 0 or r.random() < .4: x = 'x%d' % len(names); names.append(x); return ['var', x]
        c = r.choice(['a', 'b', 'c', 'option', 'order']); j = r.randrange(CH[c])
        return ['con', c, j, [] if r.random() < .3 else [s.pat(names, depth-1)]]
    def plain(s, d, n, calls, depth):
        ps = ['p%d' % i for i in range(n)]; s.defs[d] = {'parameters': ps, 'sites': {}, 'root': None}
        s.defs[d]['root'] = s.ex(d, [d+'.'+p for p in ps], calls, depth)
    def ruled(s, d, n, calls, depth):
        s.defs[d] = {'parameters': ['p%d' % i for i in range(n)], 'sites': {}, 'rules': []}
        for i in range(s.r.randrange(1, 4)):
            nm = []; P = [s.pat(nm) for _ in range(n)]
            s.defs[d]['rules'].append({'patterns': P, 'body': s.ex(d, ['%s.r%d.%s' % (d, i, x) for x in nm], calls, depth)})
        if s.r.random() < .6:
            i = len(s.defs[d]['rules']); s.defs[d]['rules'].append({'patterns': [['var', 'z%d' % j] for j in range(n)],
                'body': s.ex(d, ['%s.r%d.z%d' % (d, i, j) for j in range(n)], calls, depth)})
    def recur(s, d, mate, calls):
        """f(c.0, acc) = E ; f(c.1(x), acc) = E'[mate(tail x, acc')], for chains whose cell is ⟨head, tail⟩. mate may be f itself or another."""
        r = s.r; s.defs[d] = D = {'parameters': ['l', 'q'], 'sites': {}, 'rules': []}
        D['rules'].append({'patterns': [['con', 'c', 0, []], ['var', 'q']], 'body': s.ex(d, [d+'.r0.q'], calls, 1)})
        x, q = d+'.r1.x', d+'.r1.q'; loc = lambda b: s.site(d, ['local', b]); lit = lambda v: s.site(d, ['literal', s.label(v)])
        tail = s.site(d, ['get', loc(x), lit(1)])
        acc = r.choice([lambda: loc(q), lambda: s.site(d, ['prim', 'add', [(z := loc(q)), z]]), lambda: s.site(d, ['prim', 'add', [loc(q), s.site(d, ['get', loc(x), lit(0)])]]),
                        lambda: s.ex(d, [x, q], calls, 1), lambda: s.site(d, ['tuple', [loc(q), loc(q)]]) if r.random() < .3 else loc(q)])()
        c = s.site(d, ['call', mate, [tail, acc]]); k = r.randrange(4)
        body = c if k == 0 else s.site(d, ['prim', r.choice(['add', 'sub', 'compare']), [c, s.site(d, ['get', loc(x), lit(0)])]]) if k == 1 else \
            s.site(d, ['tuple', [loc(q), c]]) if k == 2 else s.site(d, ['prim', 'add', [lit(1), c]])
        D['rules'].append({'patterns': [['con', 'c', 1, [['var', 'x']]], ['var', 'q']], 'body': body})
def make(seed):
    r = random.Random('0312/%s' % seed); s = Doc(r); calls = []
    fam = r.choice(['plain', 'plain', 'rules', 'rules', 'recur', 'mutual'])
    if r.random() < .5: s.plain('h', r.randrange(1, 3), [], 2); calls.append(('h', len(s.defs['h']['parameters'])))
    if fam == 'rules':
        for d in ['f', 'g'][:r.randrange(1, 3)]: s.ruled(d, r.randrange(1, 3), list(calls), 2); calls.append((d, len(s.defs[d]['parameters'])))
    if fam == 'recur': s.recur('f', 'f', list(calls)); calls.append(('f', 2))
    if fam == 'mutual': s.recur('f', 'g', list(calls)); s.recur('g', 'f', list(calls)); calls += [('f', 2), ('g', 2)]
    s.budget = 40; s.defs['d'] = {'parameters': ['p'], 'sites': {}, 'root': None}
    if fam in ('recur', 'mutual') and r.random() < .8:       # recursion over the input's own structure
        v = chain(r, r.randrange(6)); loc = lambda: s.site('d', ['local', 'd.p'])
        c = s.site('d', ['call', 'f', [loc(), s.ex('d', ['d.p'], [], 1)]]); s.defs['d']['root'] = c if r.random() < .5 else s.site('d', ['prim', 'add', [c, s.site('d', ['literal', s.label(1)])]])
    else:
        v = rval(r, r.choice([1, 2, 3, 3])); s.defs['d']['root'] = s.ex('d', ['d.p'], calls, r.choice([2, 3, 4]))
    return wrap(s, v, str(seed), fam)
def wrap(s, v, name, fam=''):
    defs = {}
    for d, D in s.defs.items():                              # drop sites no path reaches (none expected)
        defs[d] = D
    return {'batch': 'R0312', 'start': name, 'context': {'admission': 'A0', 'admission_map': 'M0', 'build': 'B0', 'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': 'a3b-pair'},
            'export': 'b', 'program': 'P'+name, 'schedule': 'no-external-interruption', 'scope': 'serial-root'}, 'admissions': {'h0': s.label(v)}, 'offered': ['h0'], 'pool': s.pool,
            'builtin_pool': ['k0', 'k1'], 'grant': {'W': 10**9, 'C': 10**9}, 'declarations': [['a', 2], ['b', 3], ['c', 2]], 'program': {'definitions': defs, 'entry': 'd'}, 'selection': ['d', 'entry', 1]}, fam
