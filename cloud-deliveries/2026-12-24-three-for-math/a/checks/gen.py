"""Writes the program of 24-linear-inequalities. The small language of expressions is that of cloud-2026-12-24-algebra-read, a/checks/gen.py; every written expression gets a site of its own."""
import json
def defs():
    V = lambda n: ('local', n)
    K = lambda n: ('literal', n)
    C = lambda f, *a: ('call', f, a)
    P = lambda op, a, b: ('prim', op, a, b)
    G = lambda t, i: ('get', t, i)
    LEN = lambda t: ('length', t)
    LET = lambda x, a, b: ('let', x, a, b)
    ON = lambda e, c, *arms: ('case_of', e, c, arms)          # arms: (name of the content or None, body), case 0 first
    CMP = lambda a, b, less, equal, more: ON(P('compare', a, b), 'order', (None, less), (None, equal), (None, more))
    EQ = lambda a, b, yes, no: CMP(a, b, no, yes, no)
    TWO = lambda a, b: ('tuple', [a, b])
    IF = lambda e, yes, no: ON(e, 'truth', (None, no), (None, yes))
    zero, one, two, no, yes = K('zero'), K('one'), K('two'), K('false'), K('true')
    i, p, q, s, j = V('i'), V('p'), V('q'), V('s'), V('j')
    down = P('sub', i, one)
    # one product a * x more: into p if it is above 0, into q if it is below
    def term(a, x, go):
        t = lambda: P('mul', V('u'), V('v'))
        return ON(a, 'signed',
                  ('u', ON(x, 'signed', ('v', go(P('add', p, t()), q)), ('v', go(p, P('add', q, t()))))),
                  ('u', ON(x, 'signed', ('v', go(p, P('add', q, t()))), ('v', go(P('add', p, t()), q)))))
    D = {}
    # two numbers p, q with p - q = - b * d
    D['minus'] = (['b', 'd'], ON(V('b'), 'signed', ('u', TWO(zero, P('mul', V('u'), V('d')))), ('u', TWO(P('mul', V('u'), V('d')), zero))))
    # p, q and the products of the first i fields of a row and of a list
    D['along'] = (['r', 'x', 'i', 'p', 'q'], CMP(i, zero, no, TWO(p, q),
        LET('j', down, term(G(V('r'), j), G(V('x'), j), lambda p, q: C('along', V('r'), V('x'), j, p, q)))))
    # the same down column k of the first i rows
    D['down'] = (['A', 'y', 'k', 'i', 'p', 'q'], CMP(i, zero, no, TWO(p, q),
        LET('j', down, term(G(G(V('A'), j), V('k')), G(V('y'), j), lambda p, q: C('down', V('A'), V('y'), V('k'), j, p, q)))))
    # does the sign R stand rightly between p and q?
    D['fits'] = (['R', 'p', 'q'], ON(V('R'), 'relation', (None, CMP(p, q, yes, yes, no)), (None, CMP(p, q, yes, no, no)), (None, CMP(p, q, no, yes, no))))
    # row r, of n numbers and a right side, holds for the numbers x over d
    D['row'] = (['r', 'R', 'x', 'n', 'd'], LET('s', C('minus', G(V('r'), V('n')), V('d')), LET('t', C('along', V('r'), V('x'), V('n'), G(s, zero), G(s, one)),
        C('fits', V('R'), G(V('t'), zero), G(V('t'), one)))))
    # the first i rows hold
    D['holds'] = (['A', 'R', 'x', 'n', 'd', 'i'], CMP(i, zero, no, yes,
        LET('j', down, IF(C('row', G(V('A'), j), G(V('R'), j), V('x'), V('n'), V('d')), C('holds', V('A'), V('R'), V('x'), V('n'), V('d'), j), no))))
    # 0 if one of the first i multipliers has a sign that its row forbids; otherwise t and the multipliers of the rows with <
    D['signs'] = (['R', 'y', 'i', 't'], CMP(i, zero, no, V('t'),
        LET('j', down, LET('z', G(V('y'), j), ON(G(V('R'), j), 'relation',
            (None, ON(V('z'), 'signed', ('u', C('signs', V('R'), V('y'), j, V('t'))), ('u', zero))),
            (None, ON(V('z'), 'signed', ('u', C('signs', V('R'), V('y'), j, P('add', V('t'), V('u')))), ('u', zero))),
            (None, C('signs', V('R'), V('y'), j, V('t'))))))))
    # where the sum down column k begins: 0, or - k times the goal
    D['start'] = (['g', 'k'], ON(V('g'), 'option', (None, TWO(zero, zero)), ('u', C('minus', G(G(V('u'), zero), V('k')), G(V('u'), one)))))
    # the first i columns come to 0
    D['cancel'] = (['A', 'y', 'g', 'm', 'i'], CMP(i, zero, no, yes,
        LET('j', down, LET('s', C('start', V('g'), j), LET('t', C('down', V('A'), V('y'), j, V('m'), G(s, zero), G(s, one)),
            EQ(G(V('t'), zero), G(V('t'), one), C('cancel', V('A'), V('y'), V('g'), V('m'), j), no))))))
    # the rows, each y times, and the goal with < as one row more, come to 0 < 0 or 0 <= less than 0
    c = lambda: C('cancel', V('A'), V('y'), V('g'), V('m'), V('n'))
    D['refutes'] = (['A', 'R', 'y', 'n', 'm', 'g', 'f'], LET('t', C('signs', V('R'), V('y'), V('m'), V('f')), CMP(V('t'), zero, no, no,
        LET('s', C('start', V('g'), V('n')), LET('s', C('down', V('A'), V('y'), V('n'), V('m'), G(s, zero), G(s, one)),
            CMP(G(s, zero), G(s, one), c(), CMP(V('t'), one, no, no, c()), no))))))
    # the first i rows have w fields each
    D['wide'] = (['A', 'w', 'i'], CMP(i, zero, no, yes, LET('j', down, EQ(LEN(G(V('A'), j)), V('w'), C('wide', V('A'), V('w'), j), no))))
    A, R, m, n, e = V('A'), V('R'), V('m'), V('n'), V('e')
    # w over d has n places and solves all rows
    D['point'] = (['A', 'R', 'n', 'm', 'w', 'd'], EQ(LEN(V('w')), n, CMP(V('d'), zero, no, no, C('holds', A, R, V('w'), n, V('d'), m)), no))
    evidence = ON(V('E'), 'evidence',
        ('e', EQ(LEN(e), two, IF(C('point', A, R, n, m, G(e, zero), G(e, one)), K('solution'), no), no)),
        ('e', EQ(LEN(e), m, IF(C('refutes', A, R, e, n, m, K('no goal'), one), K('none at all'), no), no)),
        ('e', EQ(LEN(e), K('five'), LET('g', G(e, zero), LET('y', G(e, two), LET('w', G(e, K('three')), LET('d', G(e, K('four')),
            EQ(LEN(V('g')), P('add', n, one), EQ(LEN(V('y')), m, IF(C('point', A, R, n, m, V('w'), V('d')), IF(C('row', V('g'), K('equal'), V('w'), n, V('d')),
                IF(C('refutes', A, R, V('y'), n, m, ('case', 'option', 1, TWO(V('g'), G(e, one))), P('add', one, G(e, one))), K('best'), no), no), no), no), no))))), no)))
    x = V('x')
    D['main'] = (['x'], EQ(LEN(x), K('four'), LET('n', G(x, zero), LET('A', G(x, one), LET('R', G(x, two), LET('E', G(x, K('three')), LET('m', LEN(A),
        EQ(LEN(R), m, IF(C('wide', A, P('add', n, one), m), evidence, no), no)))))), no))
    return D

def written(name, params, e):
    sites = {}
    def put(e, env):
        o = 's%d' % len(sites); sites[o] = None; t = e[0]
        if t == 'local': node = ['local', env[e[1]]]
        elif t == 'literal': node = list(e)
        elif t == 'call': node = ['call', e[1], [put(a, env) for a in e[2]]]
        elif t == 'prim': node = ['prim', e[1], [put(e[2], env), put(e[3], env)]]
        elif t == 'tuple': node = ['tuple', [put(a, env) for a in e[1]]]
        elif t in ('get', 'length'): node = [t] + [put(a, env) for a in e[1:]]
        elif t == 'case': node = ['case', e[1], e[2], put(e[3], env)]
        elif t == 'let': node = ['let', put(e[2], env), put(e[3], {**env, e[1]: name + '.' + o})]
        elif t == 'case_of':
            node = ['case_of', put(e[1], env), e[2], [[k, put(b, {**env, x: f'{name}.{o}.b{k}'} if x else env)] for k, (x, b) in enumerate(e[3])], None]
        sites[o] = node; return o
    root = put(e, {p: name + '.' + p for p in params})
    return {'parameters': params, 'root': root, 'sites': sites}

def program():
    unit = lambda c, n, j: ['case', c, n, j, 'empty']
    pool = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'empty': ['tuple', []], 'false': unit('truth', 2, 0), 'true': unit('truth', 2, 1),
            'equal': unit('relation', 3, 2), 'no goal': unit('option', 2, 0), 'solution': unit('system', 3, 0), 'none at all': unit('system', 3, 1), 'best': unit('system', 3, 2)}
    return {'declarations': [['signed', 2], ['relation', 3], ['evidence', 3], ['system', 3]], 'builtin_pool': [], 'pool': pool,
            'program': {'entry': 'main', 'definitions': {k: written(k, a, e) for k, (a, e) in defs().items()}}}
if __name__ == '__main__':
    print(json.dumps(program(), ensure_ascii=False, indent=1))
