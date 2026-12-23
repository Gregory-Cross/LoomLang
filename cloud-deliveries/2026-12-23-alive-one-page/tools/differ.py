"""The smallest programs on which the branches' answers differ: largest amount under each rule."""
import one, lang
X, L, x, some = lang.X, lang.L, lang.x, lang.some
big = {'W': 10**5, 'C': 10**6, 'L': 10**6}
wide = lambda n: ('tuple', *[X('q')] * n)
def chain(n, last): # even and odd in turn
    return {'main': (['x'], ('call', 'even', x)), 'even': (['n'], ('of', ('compare', X('n'), L(0)), 'order', [(1, 'b', X('n'))], ('call', 'odd', ('sub', X('n'), L(1))))),
            'odd': (['n'], ('of', ('compare', X('n'), L(0)), 'order', [(1, 'b', X('n'))], ('call', 'even', ('sub', X('n'), L(1)))))}, n
P = [('x', ({'main': (['x'], x)}, 3)),
 ('a branch of 20 fields, not taken', ({'main': (['x'], ('of', x, 'option', [(1, 'p', X('p')), (0, 'q', wide(20))], None))}, some(3))),
 ('g(x), g(y) = y', ({'main': (['x'], ('call', 'g', x)), 'g': (['y'], X('y'))}, 3)),
 ('let a = x+1 in (a+1)+1, x of 64 digits', ({'main': (['x'], ('let', 'a', lang.inc, ('add', ('add', X('a'), L(1)), L(1))))}, 2**63)),
 ('the same without the name', ({'main': (['x'], ('add', ('add', lang.inc, L(1)), L(1)))}, 2**63)),
 ('<x> kept by a name, then g(1)', ({'main': (['x'], ('let', 'a', ('tuple', x), ('call', 'g', L(1)))), 'g': (['y'], ('tuple', X('y')))}, 3)),
 ('length(<x,x,x>): the else forms while the subject is held?', ({'main': (['x'], ('of', ('case', 'option', 0, x), 'option', [(1, 'p', X('p'))], ('tuple', x)))}, 3)),
 ('even/odd, 20 turns', chain(20, 0)), ('even/odd, 40 turns', chain(40, 0)),
 ('s+s, s = g(x) in both positions', ({'main': (['x'], ('add', ('call', 'g', x), None)), 'g': (['y'], ('add', X('y'), L(1)))}, 3)),
 ('20 operands wait for a call that comes last', ({'main': (['x'], ('tuple', *[x] * 20, ('call', 'g', x))), 'g': (['y'], X('y'))}, 3)),
 ('the call comes first', ({'main': (['x'], ('tuple', ('call', 'g', x), *[x] * 20)), 'g': (['y'], X('y'))}, 3)),
]
rows = [('call', 'scope'), ('path', 'scope'), ('one', 'scope'), ('max', 'scope'), ('call', 'last'), ('path', 'last')]
def main():
    print('%-62s' % '', *['%10s' % '/'.join(r) for r in rows])
    for n, (defs, arg) in P: print('%-62s' % n, *['%10d' % one.Run(lang.doc(defs, arg, big), *r).run()['peak'] for r in rows])
    d = lang.doc(*P[9][1], big); print('growths of s+s:', [(k[0], k[4]) for k in one.Run(d).run()['checks']])
    d = lang.doc(*P[6][1], big); print('else, subject kept by fault:', one.Run(d, fault='else-keeps-subject').run()['peak'], 'let go:', one.Run(d).run()['peak'])
    import random
    c = {r: 0 for r in rows}; worse = 0; tot = 0; ratio = []
    for s in range(1500):
        doc = lang.doc(*lang.draw(s), {'W': 400, 'C': 10**6, 'L': 10**6}); q = {r: one.Run(doc, *r).run() for r in rows}
        if q[rows[0]]['end'] == 'cap': continue
        tot += 1
        a, b = [[v + k + g for _, _, v, k, g, _ in q[r]['checks']] for r in (('call', 'scope'), ('path', 'scope'))]; worse += any(i > j for i, j in zip(a, b)) or len(a) != len(b)
        a2, b2 = [[v + k + g for _, _, v, k, g, _ in q[r]['checks']] for r in (('call', 'last'), ('call', 'scope'))]; worse += any(i > j for i, j in zip(a2, b2)) or len(a2) != len(b2)
        ratio.append(q[rows[1]]['peak'] / max(1, q[rows[0]]['peak']))
    ratio.sort(); print(tot, 'drawn programs: checks at which call > path, or last > scope:', worse, '; peak path/call median %.1f most %.1f' % (ratio[len(ratio) // 2], ratio[-1]))
one.deep(main)
