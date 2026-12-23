"""Question 2. Families where the output, or time that no output explains, outgrows the price.
usage: more.py [plant] [family ...]    Each row checks the hand-derived price; `plant` puts each price wrong by one."""
import sys
from lib import *
args = [a for a in sys.argv[1:] if a != 'plant']
PLANT = len(args) != len(sys.argv) - 1


def cmp_price(a, b):        # widths; different-width or same-width row
    return a + b + 4 + 4 * bits(2 * (a + b + 2)) + (2 * a if a == b else 0)


def sub_price(a, b):
    return 2 * a + b + 4 * bits(2 * (a + b + 2)) + 2 * (max(a, b) + 1)


def pooled(d, leaf):
    pool = {'t0': leaf}
    for i in range(d):
        pool['t%d' % (i + 1)] = ['tuple', ['t%d' % i] * 2]
    return pool


def identity(name, pool, x, **k):
    m = Def('main', ['x'])
    return start(name, pool, x, {'main': m.rooted(m.read('x'))}, **k)


def pooldag(d, leaf=1):     # the shared value is in the document; the program only reads it
    return identity('pooldag', pooled(d, leaf), 't%d' % d), [2, 0]


def poolwide(digits, d=8):  # as above, one leaf of many digits
    return pooldag(d, int('9' * digits))


def failargs(k, d=6):       # an unmatched call prints all its arguments in full
    m, f = Def('main', ['x']), Def('f', ['p%d' % i for i in range(k)])
    m.put(['call', 'f', [m.read('x') for _ in range(k)]])
    f.lit('zero')
    rules = [{'patterns': [['con', 'truth', 0, []]] + [['var', 'v%d' % i] for i in range(1, k)], 'body': 's0'}]
    return start('failargs', pooled(d, 1), 't%d' % d, {'main': m.rooted('s%d' % k), 'f': f.ruled(rules)}), [k + 2, 0]


def loop(n, form, tail=True):
    """One fixed program for every n: count n down to 0 with an accumulator; `form` writes its next value."""
    m, f = Def('main', ['x']), Def('f', ['n', 't'])
    root = m.put(['call', 'f', [m.read('x'), m.lit('one')]])
    test = f.put(['prim', 'compare', [f.read('n'), f.lit('zero')]])
    less = f.put(['prim', 'sub', [f.read('n'), f.lit('one')]])
    again = f.put(['call', 'f', [less, form(f)]])
    if not tail:
        again = f.put(['tuple', [again]])
    root2 = f.put(['case_of', test, 'order', [[1, f.read('t')]], again])
    W, C = 4, 0
    for i in range(n, -1, -1):
        W += 2 + cmp_price(bits(i), 1); C += 2
        if i:
            W += 2 + sub_price(bits(i), 1) + 1; C += bits(i - 1)
    x = {n: 'k%d' % n, 0: 'zero', 1: 'one'}
    label = 'zero' if n == 0 else 'one' if n == 1 else 'n'
    pool = {'one': 1}
    if n > 1: pool['n'] = n
    return start('loop', pool, label, {'main': m.rooted(root), 'f': f.rooted(root2)}), [W + 1, C]


def fixeddag(n):            # t := (t,t); 2 reads + 5
    d, (W, C) = loop(n, lambda f: f.put(['tuple', [f.read('t'), f.read('t')]]))
    return d, [W + 7 * n, C + 3 * n]


def plainloop(n):           # t := t
    d, (W, C) = loop(n, lambda f: f.read('t'))
    return d, [W + n, C]


def chainloop(n):           # t := (t); a chain of n one-slot tuples, all distinct
    d, (W, C) = loop(n, lambda f: f.put(['tuple', [f.read('t')]]))
    return d, [W + 4 * n, C + 2 * n]


def recursion(n):           # not a tail call: n tuples stay open. form (1+1+1)
    d, (W, C) = loop(n, lambda f: f.read('t'), tail=False)
    return d, [W + 4 * n, C + 2 * n]


def grant(digits):
    return identity('grant', {'v': 1}, 'v', grant=(10**digits, 10**digits)), [2, 0]


def choicename(length, reads=32):   # every record repeats the declared names; W = 2 reads per let step
    m = Def('main', ['x'])
    root = m.read('x')
    for _ in range(reads - 1):
        root = m.put(['let', m.read('x'), root])
    return start('names', {'v': 1}, 'v', {'main': m.rooted(root)}, decl=[('c' * length, 1)]), [reads + 1, 0]


def subjects(n):            # n nested subjects, W = 1 granted: the read inside them is refused
    m = Def('main', ['x'])
    root = m.read('x')
    for _ in range(n):
        root = m.put(['case_of', root, 'truth', [], m.lit('zero')])
    return start('subjects', {'v': 1}, 'v', {'main': m.rooted(root)}, grant=(1, 0)), [1, 0]


def emptytail(n):           # the same n subjects funded: outside subject none, all analyses give none
    d, _ = subjects(n)
    d['grant'] = {'W': 2, 'C': 0}
    return d, [2, 0]


def rulesloop(k, n=16):     # a self call that meets k failing heads each time
    m, f = Def('main', ['x']), Def('f', ['p'])
    root = m.put(['call', 'f', [m.read('x')]])
    rules = []
    for i in range(k):
        rules.append({'patterns': [['con', 'truth', 0, []]], 'body': f.lit('zero')})
    s = f.put(['local', 'f.r%d.v' % k])
    test = f.put(['prim', 'compare', [s, f.lit('zero')]])
    less = f.put(['prim', 'sub', [f.put(['local', 'f.r%d.v' % k]), f.lit('one')]])
    body = f.put(['case_of', test, 'order', [[1, f.lit('zero')]], f.put(['call', 'f', [less]])])
    rules.append({'patterns': [['var', 'v']], 'body': body})
    W, C = 3, 0
    for i in range(n, -1, -1):
        W += 2 + cmp_price(bits(i), 1); C += 2
        if i: W += 2 + sub_price(bits(i), 1) + 1; C += bits(i - 1)
    return start('rulesloop', {'one': 1, 'n': n}, 'n', {'main': m.rooted(root), 'f': f.ruled(rules)}), [W + 1, C]


def widereturn(b):
    return identity('wide', {'v': ['natural', b, '1' * b]}, 'v'), [2, 0]


def hidden(d):              # the shared tree is formed and only counted: no expansion is due
    m = Def('main', ['x'])
    names, lets = ['x'], []
    for _ in range(d):
        names.append(m.put(['let', m.put(['tuple', [m.read(names[-1]), m.read(names[-1])]]), None]))
    root = m.put(['length', m.read(names[-1])])
    for l in reversed(names[1:]):
        m.sites[l][2] = root; root = l
    return start('hidden', {'v': 1}, 'v', {'main': m.rooted(root)}), [7 * d + 2 + 3, 3 * d + 2]


FAMILIES = {'pooldag': (pooldag, (0, 4, 8, 12, 14, 15, 16)), 'poolwide': (poolwide, (1, 100, 1000, 10000)),
            'failargs': (failargs, (1, 4, 16, 64)), 'fixeddag': (fixeddag, (1, 4, 8, 12, 14)),
            'grant': (grant, (9, 1000, 10000, 40000)), 'choicename': (choicename, (1, 1000, 10000, 100000)),
            'subjects': (subjects, (1, 50, 100, 200, 400)), 'emptytail': (emptytail, (1, 50, 100, 200, 400)),
            'recursion': (recursion, (25, 50, 100, 200)), 'rulesloop': (rulesloop, (1, 50, 100, 200)),
            'plainloop': (plainloop, (50, 200, 800, 3200)), 'chainloop': (chainloop, (50, 200, 800)),
            'widereturn': (widereturn, (4096, 16384, 65536, 131072)), 'hidden': (hidden, (4, 16, 32, 64))}
if __name__ == '__main__':
    bad = 0
    print('family n | W C | input bytes, output bytes, lines, last line | user CPU s')
    for f in args or FAMILIES:
        make, ns = FAMILIES[f]
        for n in ns:
            doc, want = make(n)
            if PLANT: want = [want[0] + 1, want[1]]
            r = run(doc, timeout=30)
            if r['exit'] != 0:
                print(f, n, '| exit', r['exit'], '|', r['in'], r['out'], '|', r['cpu'], r['err'].strip()[:160]); continue
            ok = r['paid'] == want
            bad += not ok
            rows = r['raw'].splitlines()
            print(f, n, '|', *r['paid'], '|', r['in'], r['out'], len(rows), len(rows[-1]) + 1, '|', r['cpu'], '' if ok else 'PRICE EXPECTED %s' % want, flush=True)
    print('price mismatches', bad)
