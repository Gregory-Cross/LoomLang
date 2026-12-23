"""Check 4. One form for a row and for a carried value. 'scan' = the study's form (UNIFY.md), 'keep' = the reader's.
Reader's: one body, one value a turn. With a seed the value is the next carried value; 'keep' makes the row of all
turn values, plain 'for' gives the last one."""
import sys, resource
resource.setrlimit(resource.RLIMIT_AS, (2**30, 2**30))
import model
from model import bits, h, V, show
v = lambda x: ['var', x]; L = lambda x: ['lit', x]; one = lambda b: {'main': {'params': ['n'], 'body': b}}
class Scan(model.Run):                               # ['scan', i, s, bound, seed, update, emit]; owners not tracked
    def e(s, x, env, me=None):
        if x[0] != 'scan': return super().e(x, env, me)
        n = s.e(x[3], env); c = s.e(x[4], env); s.pay('reserve', n.x+1, n.x+1); row = []
        for i in range(n.x):
            b = {**env, x[1]: s.turn(i), x[2]: c}; new = s.e(x[5], b); z = s.e(x[6], {**b, 'next': new})
            s.pay('fill', h(z)); row.append(z); c = new
        t = V('t', tuple(row)); s.pay('tuple', h(c) + h(t) + 3, 3); return V('t', (c, t))
def go(cls, d, x, W=10**9, C=10**9, **k):
    m = cls(d, W=W, C=C, **k)
    for y in (V('n', x),):
        try: m.pay('entry', 1); m.own(y); m.result = show(m.call('main', [y]))
        except model.Stop: m.result = None
    return m
bad = 0
def at(tag, m, res, paid):
    global bad; ok = (m.result, m.w, m.c) == (res, *paid); bad += not ok
    print('ok ' if ok else 'BAD', tag, m.result, f'{m.w}/{m.c}/{len(m.ev)}', m.cut or '')
R = model.Run; add = lambda a, b: ['add', a, b]
# expected pairs worked out by hand from the tariff
at('table, n=2, body i', go(R, one(['keep', 'i', None, v('n'), None, v('i')]), 2), '⟨0,1⟩', (13, 5))
at('study: prefix sums and state, n=3', go(Scan, one(['scan', 'i', 's', v('n'), L(0), add(v('s'), v('i')), v('next')]), 3), '⟨3,⟨0,1,3⟩⟩', (109, 15))
K = ['keep', 'i', 's', v('n'), L(0), add(v('s'), v('i'))]
at('reader: prefix sums, n=3, state = last entry', go(R, one(K), 3), '⟨0,1,3⟩', (100, 12))
at('reader: same start, W one short stops at the last fill', go(R, one(K), 3, W=99), None, (98, 12))
at('reader: n=0 with seed gives the empty row', go(R, one(K), 0), '⟨⟩', (4, 1))
fibb = ['tuple', ['get', v('s'), L(1)], add(['get', v('s'), L(0)], ['get', v('s'), L(1)])]
a = go(Scan, one(['scan', 'i', 's', v('n'), ['tuple', L(0), L(1)], fibb, ['get', v('s'), L(0)]]), 5)
b = go(R, one(['let', 'r', ['keep', 'i', 's', v('n'), ['tuple', L(0), L(1)], fibb], ['keep', 'i', None, v('n'), None, ['get', ['get', v('r'), v('i')], L(0)]]]), 5)
print('entry other than the next value, Fibonacci row n=5: study', a.result, f'{a.w}/{a.c}', '| reader, two passes', b.result, f'{b.w}/{b.c}')
bad += (a.result, b.result) != ('⟨⟨5,8⟩,⟨0,1,1,2,3⟩⟩', '⟨1,1,2,3,5⟩')
filt = ['for', 'i', 's', v('n'), L(0), ['choose', ['compare', v('i'), L(2)], 'order', [[2, v('s')]], add(v('s'), L(1))]]
print('filter: a first loop counts the survivors, count =', go(R, one(filt), 9).result)
p = go(R, one(K), 3, plant='index'); print('planted index price is', 'caught' if (p.w, p.c) != (100, 12) else 'MISSED'); bad += (p.w, p.c) == (100, 12)
print('faults:', bad); sys.exit(bool(bad))
