"""Time that the price does not show, on this evaluator build only. Least user CPU of three runs; e is log2 of the
ratio for a doubled n, so 1 is linear and 2 quadratic. The runs called quadratic must have e > 1.6 at the last doubling.
usage: shape.py [plant]    `plant` swaps in a linear family, which must then be reported."""
import math, sys, time
from lib import *
import more


def dead(n):
    doc, want = more.identity('dead', {'v': 1}, 'v'), [2, 0]
    for i in range(n):
        d = Def('d%d' % i, ['p'])
        doc['program']['definitions'][d.name] = d.rooted(d.read('p'))
    return doc, want


def branches(n):
    m = Def('main', ['x'])
    s = m.read('x')
    m.put(['case_of', s, 'tag', [[i, m.lit('one')] for i in range(n)], None])
    return start('branches', {'one': 1, 'v': ['case', 'tag', n, n - 1, 'empty']}, 'v',
                 {'main': m.rooted('s%d' % (m.n - 1))}, [('tag', n)]), [3, 0]


def rules(n):
    m, f = Def('main', ['x']), Def('helper', ['p'])
    m.put(['call', 'helper', [m.read('x')]])
    r = [{'patterns': [['con', 'tag', i, []]], 'body': f.lit('one')} for i in range(n)]
    return start('rules', {'one': 1, 'v': ['case', 'tag', n, n - 1, 'empty']}, 'v',
                 {'main': m.rooted('s1'), 'helper': f.ruled(r)}, [('tag', n)]), [4, 0]


def poolsize(n):    # n naturals nobody but the entry reads
    return more.identity('pool', {'v%d' % i: i + 1 for i in range(n)}, 'v0'), [2, 0]


def looppool(n):    # 200 turns of one loop beside n unread naturals; each turn forms a difference
    doc, want = more.plainloop(200)
    doc['pool'].update({'u%d' % i: i + 1000 for i in range(n)})
    return doc, want


def unprinted(b):   # a wide natural that is only asked for its length: read, and never printed
    m = Def('main', ['x'])
    m.put(['length', m.read('x')])
    return start('unprinted', {'v': ['natural', b, '1' * b]}, 'v', {'main': m.rooted('s1')}), [2 + b + 1, 0]


def numeral(d):     # d digits given as a numeral
    return more.identity('digits', {'v': int('9' * d)}, 'v'), [2, 0]


rows = [('plant: long choice name', more.choicename, (100000, 200000, 400000), 1) if 'plant' in sys.argv else
        ('rules', rules, (1024, 2048, 4096), 1), ('nested subjects, funded', more.emptytail, (1024, 2048, 4096), 1),
        ('branches', branches, (1024, 2048, 4096), 1), ('dead', dead, (1024, 2048, 4096), 0),
        ('wide returned, bits', more.widereturn, (32768, 65536), 1), ('same, never printed', unprinted, (32768, 65536), 1),
        ('decimal in and out, digits', numeral, (20000, 40000), 1), ('grant, digits', more.grant, (10000, 20000), 1),
        ('unread pool', poolsize, (1000, 2000, 4000), 0), ('loop beside a pool', looppool, (0, 2000, 4000), 0)]
if __name__ == '__main__':
    bad, wall = 0, []
    for _ in range(21):
        t = time.monotonic()
        run(more.identity('launch', {'v': 1}, 'v'))
        wall.append(time.monotonic() - t)
    print('launch of the smallest start, W = 2: median wall ms', round(1000 * sorted(wall)[10], 2))
    for name, make, ns, quadratic in rows[:1] if 'plant' in sys.argv else rows:
        cpu, out = [], []
        for n in ns:
            doc, want = make(n)
            r = fastest(doc)
            assert r['paid'] == want, (name, n, r.get('paid'), r['err'])
            cpu.append(r['cpu']); out.append(r['out'])
        e = [round(math.log2(b / a), 2) if a and b else None for a, b in zip(cpu, cpu[1:])]
        ok = not quadratic or (e[-1] or 0) > 1.6
        bad += not ok
        print(name, ns, '| W C', want, '| output bytes', out, '| CPU s', cpu, '| e', e, '' if ok else 'NOT QUADRATIC', flush=True)
    print('shapes that failed', bad)
