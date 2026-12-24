"""PROPOSED. What the missing test costs, when the program has it. usage: python3 guards.py"""
from programs import *
def run(name, defs, value, zero):
    r = deep(lambda: Run(build(defs, 'main', value, 'one'), zero, 'one').go())
    print(name, zero, r.end, [10 ** 6 - r.W, 10 ** 6 - r.C], sep='\t')
p, body = P2['main']
def guard(e):                                                       # after 'let D' ask whether D is 0; a tuple () says "no single solution"
    if isinstance(e, tuple) and e[0] == 'let' and e[1] == 'D': return ('let', 'D', e[2], iszero('D', ('tup',), e[3]))
    return ('let', e[1], e[2], guard(e[3]))
G2 = {'main': (p, guard(body))}
q, one = P3['one']
G3 = {**P3, 'one': (q, ('let', 'r', iszero('d', at('c', 0), at(('divmod', at('c', 0), 'd'), 1)), one[3]))}
for zero in ('pair', 'undefined'):
    run('P2 one solution, no test', P2, z(2, 3, 1, 1, -1, 3), zero); run('P2 one solution, with test', G2, z(2, 3, 1, 1, -1, 3), zero)
    run('P2 many solutions, with test', G2, z(1, 2, 3, 2, 4, 6), zero)
    run('P3, no test', P3, (z(6, -5, -2, 1), Z(6)), zero); run('P3, with test', G3, (z(6, -5, -2, 1), Z(6)), zero)
less = {'pow': (('x', 'n'), ('case', ('compare', 'n', 0), 'order', {0: ('none',), 1: Z(1)}, ('mul', 'x', ('call', 'pow', 'x', ('minus', 'n', 1))))),
        'main': (('p',), ('call', 'pow', at('p', 0), at('p', 1)))}
run('power 2^(-2), with a branch for less', less, z(2, -2), 'pair'); run('power 2^5, the same', less, (2, 5), 'pair')
