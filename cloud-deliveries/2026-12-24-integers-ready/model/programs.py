"""PROPOSED. The five first programs, and the two that separate one kind of number from two. Runs them under each choice.
Z(3) and int(e) matter only with two kinds of number; with one kind they are 3 and e. usage: python3 programs.py [write FOLDER]"""
import json, pathlib, sys
from run import Run, deep, text

class Z(int): pass

def build(defs, entry, value, kinds, grant=(10 ** 6, 10 ** 6)):
    pool, program = {}, {}
    def label(v):
        integer = isinstance(v, Z) and kinds == 'two'
        if isinstance(v, tuple): form, name = ['tuple', [label(x) for x in v]], 't' + '_'.join(label(x) for x in v)
        elif integer: form, name = ['integer', int(v)], 'z%d' % v
        else: form, name = int(v), 'n%d' % v
        pool[name] = form; return name
    for f, (params, body) in defs.items():
        sites = {}
        def put(e, env):
            o = 's%d' % len(sites); sites[o] = None
            if isinstance(e, str): node = ['local', env[e]]
            elif isinstance(e, int): node = ['literal', label(e)]
            elif e[0] == 'let': node = ['let', put(e[2], env), put(e[3], {**env, e[1]: f + '.' + o})]
            elif e[0] == 'case':
                node = ['case_of', put(e[1], env), e[2], [[j, put(b, env)] for j, b in e[3].items()], put(e[4], env) if len(e) > 4 else None]
            elif e[0] == 'call': node = ['call', e[1], [put(a, env) for a in e[2:]]]
            elif e[0] == 'tup': node = ['tuple', [put(a, env) for a in e[1:]]]
            elif e[0] == 'none': node = ['literal', 'none']; pool['none'] = ['case', 'option', 2, 0, label(())]
            elif e[0] in ('get', 'length'): node = [e[0]] + [put(a, env) for a in e[1:]]
            elif e[0] in ('int', 'nat'):
                if kinds == 'one': del sites[o]; return put(e[1], env)
                node = ['prim', e[0], [put(e[1], env)]]
            else: node = ['prim', 'sub' if e[0] == 'minus' and kinds == 'two' else e[0], [put(a, env) for a in e[1:]]]
            sites[o] = node; return o
        root = put(body, {p: f + '.' + p for p in params})
        program[f] = {'parameters': list(params), 'root': root, 'sites': sites}
    x = label(value)
    return {'batch': 'Z', 'start': 'start', 'context': {'admission': 'A', 'admission_map': 'M', 'build': 'B',
            'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': 'z-pair'}, 'export': 'b', 'program': 'P',
            'schedule': 'no-external-interruption', 'scope': 'serial-root'}, 'pool': pool, 'admissions': {'h': x}, 'offered': ['h'],
            'builtin_pool': [], 'grant': {'W': grant[0], 'C': grant[1]}, 'declarations': [],
            'program': {'entry': entry, 'definitions': program}, 'selection': [entry, 'entry', 1]}

def at(t, i): return ('get', t, i)
def let(*a):                                                        # let('x', e, 'y', e, ..., body)
    return a[0] if len(a) == 1 else ('let', a[0], a[1], let(*a[2:]))
def order(x, y, less, equal, greater): return ('case', ('compare', x, y), 'order', {0: less, 1: equal, 2: greater})
def iszero(x, yes, no): return ('case', ('compare', x, Z(0)), 'order', {1: yes}, no)
def minus(x, y): return ('minus', x, y)

BEZOUT = {'euclid': (('r', 'u', 'v', 'R', 'U', 'V'),
    iszero('R', order('r', Z(0), ('tup', minus(Z(0), 'r'), minus(Z(0), 'u'), minus(Z(0), 'v')), ('tup', 'r', 'u', 'v'), ('tup', 'r', 'u', 'v')),
        let('d', ('divmod', 'r', 'R'), 'q', at('d', 0),
            ('call', 'euclid', 'R', 'U', 'V', at('d', 1), minus('u', ('mul', 'q', 'U')), minus('v', ('mul', 'q', 'V'))))))}
P1 = {**BEZOUT, 'main': (('p',), ('call', 'euclid', at('p', 0), Z(1), Z(0), at('p', 1), Z(0), Z(1)))}
P2 = {'main': (('p',), let('a', at('p', 0), 'b', at('p', 1), 'e', at('p', 2), 'c', at('p', 3), 'd', at('p', 4), 'f', at('p', 5),
        'D', minus(('mul', 'a', 'd'), ('mul', 'b', 'c')),
        'x', ('divmod', minus(('mul', 'e', 'd'), ('mul', 'b', 'f')), 'D'),
        'y', ('divmod', minus(('mul', 'a', 'f'), ('mul', 'e', 'c')), 'D'),
        iszero(at('x', 1), iszero(at('y', 1), ('tup', at('x', 0), at('y', 0)), ('none',)), ('none',))))}
P3 = {'at': (('c', 'x', 'i', 's'), ('case', ('compare', 'i', 0), 'order',      # Horner: c0 + x(c1 + x(c2 ...))
        {1: 's'}, let('j', ('sub', 'i', 1), ('call', 'at', 'c', 'x', 'j', ('add', ('mul', 's', 'x'), at('c', 'j')))))),
      'try': (('c', 'd', 'N', 'found'), order('d', 'N', ('call', 'one', 'c', 'd', 'N', 'found'), ('call', 'one', 'c', 'd', 'N', 'found'), 'found')),
      'one': (('c', 'd', 'N', 'found'), let('r', at(('divmod', at('c', 0), 'd'), 1), 'next', ('add', 'd', Z(1)),
        iszero('r', let('v', ('call', 'at', 'c', 'd', ('length', 'c'), Z(0)),
            iszero('v', ('call', 'try', 'c', 'next', 'N', ('tup', 'd', 'found')), ('call', 'try', 'c', 'next', 'N', 'found'))),
            ('call', 'try', 'c', 'next', 'N', 'found')))),
      'main': (('p',), let('N', at('p', 1), ('call', 'try', at('p', 0), minus(Z(0), 'N'), 'N', ('tup',))))}
P4 = {**BEZOUT, 'main': (('p',), let('r', at('p', 0), 'm', at('p', 1), 's', at('p', 2), 'n', at('p', 3),
        'e', ('call', 'euclid', 'm', Z(1), Z(0), 'n', Z(0), Z(1)), 'g', at('e', 0),
        'k', ('divmod', minus('s', 'r'), 'g'),
        iszero(at('k', 1), let('M', at(('divmod', ('mul', 'm', 'n'), 'g'), 0),
            'x', ('add', 'r', ('mul', 'm', ('mul', at('e', 1), at('k', 0)))), at(('divmod', 'x', 'M'), 1)), ('none',))))}
P5 = {'sum': (('t', 'i', 's'), ('case', ('compare', 'i', ('length', 't')), 'order',
        {0: ('call', 'sum', 't', ('add', 'i', 1), ('add', 's', at('t', 'i')))}, 's')),
      'main': (('t',), at(('divmod', ('call', 'sum', 't', 0, Z(0)), ('int', ('length', 't'))), 0))}
FORGOT = {**P5, 'main': (('t',), at(('divmod', ('call', 'sum', 't', 0, Z(0)), ('length', 't')), 0))}
def power(less):
    return {'pow': (('x', 'n'), ('case', ('compare', 'n', 0), 'order', {1: Z(1)}, ('mul', 'x', ('call', 'pow', 'x', (less, 'n', 1))))),
            'main': (('p',), ('call', 'pow', at('p', 0), at('p', 1)))}
z = lambda *v: tuple(map(Z, v))
CASES = [
    ('P1 Bezout of 240 and -46', P1, z(240, -46)), ('P1 Bezout of -7 and 0', P1, z(-7, 0)),
    ('P2 2x+3y=1, x-y=3', P2, z(2, 3, 1, 1, -1, 3)), ('P2 x+2y=3, 2x+4y=6: many solutions', P2, z(1, 2, 3, 2, 4, 6)),
    ('P2 x+2y=3, 2x+4y=7: no solution', P2, z(1, 2, 3, 2, 4, 7)),
    ('P3 roots of xxx-2xx-5x+6 in -6..6', P3, (z(6, -5, -2, 1), Z(6))), ('P3 roots of xx-x in -2..2', P3, (z(0, -1, 1), Z(2))),
    ('P4 x = 2 mod 3, x = -2 mod 5', P4, z(2, 3, -2, 5)), ('P4 x = 2 mod 3, x = 8 mod 0', P4, z(2, 3, 8, 0)),
    ('P5 mean of 3, -4, -6', P5, z(3, -4, -6)), ('P5 mean of the empty list', P5, ()),
    ('mean without int(...)', FORGOT, z(3, -4, -6)),
    ('power 2^5, counting down by sub', power('sub'), (Z(2), 5)), ('power 2^(-2), counting down by sub', power('sub'), z(2, -2)),
    ('power 2^(-2), counting down by minus', power('minus'), z(2, -2))]

if __name__ == '__main__':
    print('program', *(k + ' kind, x/0 ' + o for k in ('one', 'two') for o in ('pair', 'undefined', 'lost', 'stop')), sep='\t')
    for i, (name, defs, value) in enumerate(CASES):
        row = []
        for kinds in ('one', 'two'):
            for zero in ('pair', 'undefined', 'lost', 'stop'):
                doc = build(defs, 'main', value, kinds)
                r = deep(lambda: Run(doc, zero, kinds).go())
                e = r.end; W, C = 10 ** 6 - r.W, 10 ** 6 - r.C
                row.append('%s [%d,%d]' % (e['result'] if 'result' in e else 'STOP ' + ' '.join(map(str, e['stop'].values())), W, C))
                if len(sys.argv) > 2 and kinds == 'one' and zero == 'pair':
                    p = pathlib.Path(sys.argv[2]); p.mkdir(exist_ok=True)
                    (p / ('%02d.json' % i)).write_text(json.dumps(doc, separators=(',', ':')) + '\n')
        print(name, *row, sep='\t')
