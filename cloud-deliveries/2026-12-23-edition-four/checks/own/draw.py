"""draw.py SEED N : drawn starts, one JSON document a line. Families: d direct operation, w wrong kind, c certified stop, p nested program."""
import sys, json, random
import e4
R = random.Random(int(sys.argv[1])); N = int(sys.argv[2])
SEVEN = ['mul', 'divmod', 'shl', 'shr', 'and', 'or', 'xor']; OLD = ['add', 'sub', 'compare']
def num(w): return 0 if w == 0 else R.choice([1 << (w - 1), (1 << w) - 1, (1 << (w - 1)) + R.getrandbits(max(1, w - 1)) % (1 << (w - 1)), (1 << (w - 1)) | 1 if w > 1 else 1])
def anynum(): return num(R.choice([0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 5, 6, 7, 8, 9, 16, 17, 31, 33, 64, 65, 90]))
def spell(n): b = bin(n)[2:][::-1]; return R.choice([n, n, ['natural', len(b), b]])
def doc(name, pool, off, sites, root, W, C, decl, defs=None, sched='no-external-interruption', sel=None, bp=()):
    d = {'d': {'parameters': ['p'], 'root': root, 'sites': sites}}; d.update(defs or {})
    return {'batch': 'R', 'start': name, 'context': {'admission': 'A', 'admission_map': 'M', 'build': 'B', 'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': 'a4-pair'}, 'export': 'b', 'program': 'P', 'schedule': sched, 'scope': 'serial-root'},
            'pool': pool, 'admissions': {'h': off}, 'offered': ['h'], 'builtin_pool': list(bp), 'grant': {'W': W, 'C': C}, 'declarations': decl, 'program': {'entry': 'd', 'definitions': d}, 'selection': sel or ['d', root, 1]}
class Pool:
    def __init__(s): s.p = {}; s.by = {}
    def add(s, v):                      # contents once
        k = json.dumps(v if not (isinstance(v, list) and v[0] == 'natural') else int(v[2][::-1], 2))
        if k not in s.by: s.by[k] = R.choice(['x', 'v', '', 'é ', '0'][:2]) + str(len(s.p)); s.p[s.by[k]] = v
        return s.by[k]
    def n(s, n): return s.add(spell(n))
    def wrong(s):
        t = R.randrange(9)
        if t == 0: return s.add(['tuple', []])
        if t == 1: return s.add(['case', 'option', 2, 0, s.add(['tuple', []])])
        if t == 2: return s.add(['case', 'truth', 2, R.randrange(2), s.add(['tuple', []])])
        if t == 3: return s.add(['case', 'order', 3, R.randrange(3), s.add(['tuple', []])])
        if t == 4: return s.add(['case', 'a', 2, R.randrange(2), s.n(anynum())])
        if t == 5: return s.add(['tuple', [s.n(anynum())]])
        if t == 6: return s.add(['tuple', [s.n(0), s.n(anynum()), s.add(['tuple', []])]])
        if t == 7: return s.add(['case', 'option', 2, 1, s.n(0)])
        return s.add(['case', 'a', 2, 1, s.wrong()])
def paid(D):                            # own evaluator with plenty: the events of the run
    raw = json.dumps(D, ensure_ascii=False).encode(); c, out, why = e4.evaluate(raw, 'ordinary'); return [json.loads(l) for l in out.splitlines()] if c == 0 else None
def tune(D, site):                      # grants at the edge of the event at `site`
    D['grant'] = {'W': 10 ** 6, 'C': 10 ** 6}; rs = paid(D)
    if not rs: return D
    e = [r for r in rs if r['kind'] == 'private-event' and r['definition'] == site[0] and r['occurrence'] == site[1]]
    if not e: return D
    e = R.choice(e); w, c = e['requested'] or [0, 0]; w = w or 300; c = c or 0; Wb = 10 ** 6 - e['balances_before'][0]; Cb = 10 ** 6 - e['balances_before'][1]
    D['grant'] = {'W': max(0, Wb + max(0, w + R.choice([0, 0, 0, 0, -1, -1, 1, 300, -R.randrange(1, w + 2)]))), 'C': Cb + max(0, c + R.choice([0, 0, 0, -1, -1, -1, 1, 40, -2, -c]))}
    if R.random() < .25: D['context']['schedule'] = {'selection': site + [e['visit']], 'after': R.choice(['before-quote', 'hold', 'commit', 'commit']), 'cause': R.choice(['halt', '', 'no "x"'.replace('"', "'")])}
    D['selection'] = R.choice([site + [1], site + [2], ['d', 'entry', 1]]); return D
def direct(i, wrongkind):
    P = Pool(); op = R.choice(SEVEN * 4 + OLD); x, y = anynum(), anynum()
    if op in ('shl', 'shr') and not wrongkind:
        a = e4.bits(x); y = R.choice([0, 1, 2, a - 1, a, a + 1, 2 * a, y % 200, 7, 8, max(0, 2 ** e4.bits(a) - 1), 2 ** e4.bits(a)])
    if op == 'divmod' and R.random() < .3: y = R.choice([1, 2, 3, x, max(1, x - 1), x + 1, 0])
    X, Y = P.n(x), P.n(y)
    if wrongkind:
        k = R.randrange(4)
        if k != 1: X = P.wrong()
        if k != 0: Y = P.wrong()
        if op == 'divmod' and k == 0: Y = P.n(R.choice([0, y]))
    sites = {'n': ['prim', op, ['a', 'b']], 'a': ['local', 'd.p'], 'b': ['literal', Y]}; root = 'n'; t = R.randrange(14)
    if t == 0: sites['n'][2] = ['a', 'a']; del sites['b']
    if t == 1: sites = {'n': ['prim', op, ['b', 'a']], 'a': ['local', 'd.p'], 'b': ['literal', Y]}
    if t == 2: sites.update(b=['prim', 'sub', ['c', 'e']], c=['literal', Y], e=['literal', Y])     # a formed zero, or none
    if t == 3: sites.update(b=['get', 'c', 'e'], c=['literal', Y], e=['literal', P.n(R.randrange(3))])  # none by get
    if t == 4: sites.update(r=['tuple', ['n', 'q']], q=['literal', X]); root = 'r'
    if t == 5: sites.update(r=['prim', R.choice(SEVEN), ['q', 'n']], q=['literal', Y]); root = 'r'
    if t == 6: sites.update(r=['case_of', 'n', R.choice(['option', 'order', 'a']), [], 'q'], q=['literal', X]); root = 'r'
    if t == 7: sites.update(r=['let', 'n', 'q'], q=['prim', R.choice(SEVEN), ['s', 'u']], s=['local', 'd.r'], u=['local', 'd.r']); root = 'r'
    if t == 8: sites.update(b=['tuple', ['c']], c=['literal', Y])
    if t == 9: P.wrong(); P.n(0)                                                                      # unused values
    return tune(doc(f'{"wd"[not wrongkind]}{i}', P.p, X, sites, root, 9, 9, R.choice([[['a', 2]], {'a': 2}]), bp=[P.wrong()] if R.random() < .1 else []), ['d', 'n'])
def certified(i):
    P = Pool(); x = R.choice([0, 0, 1, 1, 1, 2, 3, anynum()]); b = R.choice([3, 3, 4, 4, 5, 6, 7, 8, 12, 20, 70, 300]); y = num(b); W = R.randrange(0, 2 ** min(b - 1, 40)); W = R.choice([W, 0, 1, 2 ** (b - 2) - 1, 2 ** (b - 2) - 2, 2 ** (b - 2), 2 ** (b - 3)])
    a = e4.bits(x); l, u = 2 ** (b - 1), 2 ** b - 1; C = R.choice([0, 0, 1, 1, 2, l - 1, l, a + l - 1, a + l, a + l + 1, u, a + u - 1, a + u, a + u + 1, a, R.randrange(2 ** min(b, 60))])
    sites = {'n': ['prim', 'shl', ['a', 'b']], 'a': ['local', 'd.p'], 'b': ['literal', P.n(y)]}; root = 'n'; t = R.randrange(8)
    if t == 0: sites.update(r=['tuple', ['n', 'q']], q=['local', 'd.p']); root = 'r'
    if t == 1: sites.update(r=['case_of', 'n', 'order', [[1, 'q']], 'z'], q=['local', 'd.p'], z=['local', 'd.p']); root = 'r'
    if t == 2: sites.update(r=['prim', 'divmod', ['n', 'q']], q=['local', 'd.p']); root = 'r'
    D = doc(f'c{i}', P.p, P.n(x), sites, root, W + 3, C, [], sel=R.choice([['d', 'n', 1], ['d', 'a', 1]]))
    if R.random() < .15: D['context']['schedule'] = {'selection': ['d', 'n', 1], 'after': R.choice(['before-quote', 'hold', 'commit']), 'cause': 'c'}
    return D
def program(i):
    P = Pool(); F = {}; names = ['f', 'g'][:R.randrange(3)]; use = {n: 0 for n in names}; par = {n: ['q', 'entry'][:0] + ['q', 'w'][:R.randrange(1, 3)] for n in names}
    class B:
        def __init__(s, d): s.d = d; s.S = {}
        def put(s, x): k = f's{len(s.S)}'; s.S[k] = None; s.S[k] = x; return k
        def gen(s, sc, dep, calls, operand=False):
            k = f's{len(s.S)}'; s.S[k] = 0; g = lambda sc=sc, **o: s.gen(sc, dep - 1, calls, **o); r = R.random()
            if dep <= 0 or r < .12:
                if R.random() < .6: x = ['local', R.choice(sc)]
                else: x = ['literal', P.wrong() if R.random() < .35 else P.n(anynum() % 1000)]
            elif r < .62:
                op = R.choice(SEVEN * 3 + OLD)
                if R.random() < .1: a = g(operand=True); x = ['prim', op, [a, a]]
                else: x = ['prim', op, [g(operand=True), g(operand=True)]]
            elif r < .69: x = ['let', g(), g(sc + [f'{s.d}.{k}'], operand=operand)]
            elif r < .76: x = ['tuple', [g() for _ in range(R.randrange(4))]]
            elif r < .80: c, m = R.choice([('option', 2), ('a', 2), ('order', 3)]); x = ['case', c, R.randrange(m), g()]
            elif r < .85: x = ['get', g(operand=True), g(operand=True)]
            elif r < .87: x = ['length', g(operand=True)]
            elif r < .94 and calls: f = R.choice(calls); x = ['call', f, [g() for _ in par[f]]]
            elif not operand:
                c, m = R.choice([('option', 2), ('a', 2), ('order', 3)]); br = [[j, g(sc + [f'{s.d}.{k}.b{n}'])] for n, j in enumerate(R.sample(range(m), R.randrange(m + 1)))]
                x = ['case_of', g(), c, br, g() if len(br) < m or R.random() < .2 else None]
            else: x = ['literal', P.n(R.randrange(4))]
            s.S[k] = x; return k
    prev = []
    for n in names:
        b = B(n)
        if R.random() < .5: F[n] = {'parameters': par[n], 'root': b.gen([f'{n}.{p}' for p in par[n]], 2, prev), 'sites': b.S}
        else:
            rules = []
            for q in range(R.randrange(1, 4)):
                vs = []
                def pat(d=0):
                    if d > 1 or R.random() < .4: v = R.choice(['entry', 'v', 'u']) + str(len(vs)) if vs else 'entry'; vs.append(f'{n}.r{q}.{v}'); return ['var', v]
                    c, m = R.choice([('option', 2), ('a', 2), ('order', 3)]); return ['con', c, R.randrange(m), [pat(d + 1)] if R.random() < .7 else []]
                ps = [pat() for _ in par[n]]; rules.append({'patterns': ps, 'body': b.gen(vs or [None], 1, prev) if vs else b.put(['literal', P.n(R.randrange(9))])})
            F[n] = {'parameters': par[n], 'rules': rules, 'sites': b.S}
        prev = prev + [n]
    b = B('d'); root = b.gen(['d.p'], R.choice([2, 3, 3]), names); D = doc(f'p{i}', P.p, P.wrong() if R.random() < .4 else P.n(anynum() % 1000), b.S, root, 9, 9, [['a', 2]], F)
    pr = [k for k, s in b.S.items() if s[0] == 'prim' and s[1] in SEVEN]; return tune(D, ['d', R.choice(pr or [root])])
for i in range(N if __name__ == '__main__' else 0):
    r = R.random(); D = direct(i, False) if r < .3 else direct(i, True) if r < .52 else certified(i) if r < .72 else program(i)
    print(json.dumps(D, ensure_ascii=R.random() < 0, separators=(',', ':')))
