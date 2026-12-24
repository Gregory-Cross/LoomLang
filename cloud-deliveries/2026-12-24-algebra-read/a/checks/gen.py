"""Writes the program of 23-linear-equations. A small language of expressions; every written expression gets a site of its own."""
import json, sys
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
    zero, one, two, no = K('zero'), K('one'), K('two'), K('false')
    i, p, q, r = V('i'), V('p'), V('q'), V('r')
    down = P('sub', i, one)
    # one term a * x more: into the sum p of the positive products, or into the sum q of the negative ones
    def term(a, x, go):
        t = lambda: P('mul', V('u'), V('v'))
        return ON(a, 'signed',
                  ('u', ON(x, 'signed', ('v', go(P('add', p, t()), q)), ('v', go(p, P('add', q, t()))))),
                  ('u', ON(x, 'signed', ('v', go(p, P('add', q, t()))), ('v', go(P('add', p, t()), q)))))
    D = {}
    # ⟨p, q⟩ plus the products of the first i fields of a row and of a list
    D['along'] = (['r', 'x', 'i', 'p', 'q'], CMP(i, zero, no, ('tuple', [p, q]),
        LET('j', down, term(G(r, V('j')), G(V('x'), V('j')), lambda p, q: C('along', r, V('x'), V('j'), p, q)))))
    # the same down column k of the first i rows
    D['down'] = (['A', 'y', 'k', 'i', 'p', 'q'], CMP(i, zero, no, ('tuple', [p, q]),
        LET('j', down, term(G(G(V('A'), V('j')), V('k')), G(V('y'), V('j')), lambda p, q: C('down', V('A'), V('y'), V('k'), V('j'), p, q)))))
    # is p − q the number b · d?
    bd = lambda: P('mul', V('u'), V('d'))
    D['meets'] = (['s', 'b', 'd'], ON(V('b'), 'signed',
        ('u', EQ(G(V('s'), zero), P('add', G(V('s'), one), bd()), K('true'), no)),
        ('u', EQ(P('add', G(V('s'), zero), bd()), G(V('s'), one), K('true'), no))))
    # the first i equations hold for the numbers x over d
    D['holds'] = (['A', 'x', 'n', 'd', 'i'], CMP(i, zero, no, K('solution'),
        LET('j', down, LET('r', G(V('A'), V('j')), EQ(LEN(r), P('add', V('n'), one),
            ON(C('meets', C('along', r, V('x'), V('n'), zero, zero), G(r, V('n')), V('d')), 'truth',
               (None, no), (None, C('holds', V('A'), V('x'), V('n'), V('d'), V('j')))), no)))))
    # the first i columns of the sum of the equations, each y times, are 0
    D['cancels'] = (['A', 'y', 'm', 'i'], CMP(i, zero, no, K('none at all'),
        LET('j', down, LET('s', C('down', V('A'), V('y'), V('j'), V('m'), zero, zero),
            EQ(G(V('s'), zero), G(V('s'), one), C('cancels', V('A'), V('y'), V('m'), V('j')), no)))))
    # the first i rows have w fields each
    D['wide'] = (['A', 'w', 'i'], CMP(i, zero, no, K('true'),
        LET('j', down, EQ(LEN(G(V('A'), V('j'))), V('w'), C('wide', V('A'), V('w'), V('j')), no))))
    A, n, m, e = lambda: G(V('x'), one), lambda: G(V('x'), zero), V('m'), V('e')
    solution = EQ(LEN(e), two, LET('w', G(e, zero), EQ(LEN(V('w')), V('n'),
        CMP(G(e, one), zero, no, no, C('holds', V('A'), V('w'), V('n'), G(e, one), m)), no)), no)
    none = EQ(LEN(e), m, ON(C('wide', V('A'), P('add', V('n'), one), m), 'truth', (None, no), (None,
        LET('s', C('down', V('A'), e, V('n'), m, zero, zero),
            CMP(G(V('s'), zero), G(V('s'), one), C('cancels', V('A'), e, m, V('n')), no, C('cancels', V('A'), e, m, V('n')))))), no)
    D['main'] = (['x'], EQ(LEN(V('x')), K('three'), LET('n', n(), LET('A', A(), LET('m', LEN(V('A')),
        ON(G(V('x'), two), 'evidence', ('e', solution), ('e', none))))), no))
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
    pool = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'empty': ['tuple', []], 'false': ['case', 'truth', 2, 0, 'empty'], 'true': ['case', 'truth', 2, 1, 'empty'],
            'solution': ['case', 'linear', 2, 0, 'empty'], 'none at all': ['case', 'linear', 2, 1, 'empty']}
    return {'declarations': [['signed', 2], ['evidence', 2], ['linear', 2]], 'builtin_pool': [], 'pool': pool,
            'program': {'entry': 'main', 'definitions': {k: written(k, a, e) for k, (a, e) in defs().items()}}}
if __name__ == '__main__':
    print(json.dumps(program(), ensure_ascii=False, indent=1))
