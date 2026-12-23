"""Random finite domains (unions of kinds, tags, arities, widths), their members, and offering a value to a start."""
import copy, itertools, random
import own, gen
F = frozenset
def rdom(r, d):
    out = set()
    for _ in range(r.choice([1, 1, 2, 2, 3])):
        k = r.random()
        if d == 0 or k < .35: out.add(('n',)+r.choice([(0, 1), (0, 1), (2, 3), (4, 7), (0, 3), (1, 5), (1, 1), (0, 0), (3, 4)]))
        elif k < .45: out.add(own.UNIT)
        elif k < .7: out.add(('t', tuple(rdom(r, d-1) for _ in range(r.randrange(1, 4)))))
        else: c = r.choice(['a', 'b', 'option', 'order']); out.add(('c', c, r.randrange(gen.CH[c]), rdom(r, d-1) if r.random() < .7 else own.D0))
    return F(out)
def chains(r, n):
    D = F([('c', 'c', 0, own.D0)])
    for _ in range(n): D = (F([('c', 'c', 0, own.D0)]) if r.random() < .6 else F()) | F([('c', 'c', 1, F([('t', (F([('n',)+r.choice([(0, 1), (2, 3), (1, 1)])]), D))]))])
    return D
def count(D): 
    t = 0
    for x in D:
        if x[0] == 'n': t += x[2]-x[1]+1
        elif x[0] == 't':
            p = 1
            for f in x[1]: p *= count(f)
            t += p
        else: t += count(x[3])
    return t
def members(D):
    S = set()
    for x in D:
        if x[0] == 'n': S |= set(range(x[1], x[2]+1))
        elif x[0] == 't': S |= {('t', q) for q in itertools.product(*map(members, x[1]))}
        else: S |= {('c', x[1], x[2], q) for q in members(x[3])}
    return S
def offer(doc, v, tag):
    d = copy.deepcopy(doc); s = gen.Doc(random.Random(0)); s.pool = d['pool']; s.lab = {}
    g = own.pool_value(doc); s.lab = {g(k): k for k in doc['pool']}; d['admissions'] = {'h0': s.label(v)}; d['start'] += '-'+tag; return d
def pick(i, fam, r, most=150):
    for _ in range(200):
        D = chains(r, r.randrange(1, 5)) if fam in ('recur', 'mutual') and r.random() < .8 else rdom(r, r.choice([1, 2, 2, 3]))
        if 1 < count(D) <= most: return D
