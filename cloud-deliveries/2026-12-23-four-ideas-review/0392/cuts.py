"""Where a run with a table can stop, what is paid then, and the smallest cases for the price questions.
usage: cuts.py [fault]"""
import sys
from tab import M, bits
from prog import *
bad = 0; F = 'free-turn' if len(sys.argv) > 1 else None
def check(what, got, want):
    global bad; ok = got == want; bad += not ok; print('ok  ' if ok else 'BAD ', what, got, '' if ok else 'wanted %s' % (want,))
ID = {'main': (['n'], ('table','i','n','i'))}
def go(defs, x, W=10**12, C=10**12, **k):
    m = M(defs, W, C, fault=F, **k); r = m.run(x); return r, tuple(m.p), m
print('A. table i < n of i: entry 1, read 1, reserve (n+1,n+1), turn (1+bits i, bits i), read 1, fill bits i')
for n in (0,1,2,5): # by formula: W = 2 + (n+1) + sum(2+2 bits i), C = n+1+sum bits i
    s = sum(map(bits, range(n))); r, p, m = go(ID, n); check('n=%d' % n, (r[1], p), (tuple(range(n)), (3+n+2*n+2*s, n+1+s)))
print('B. every grant W 0..14 x C 0..6 for n=2: the stop is the first unpaid event of the full list')
full = [('entry',1,0),('read',1,0),('table.reserve',3,3),('table.index',2,1),('read',1,0),('table.fill',1,0),('table.index',2,1),('read',1,0),('table.fill',1,0)]
kinds = {}; wrong = 0
for W in range(15):
    for C in range(7):
        w = c = 0; want = 'return'
        for e, a, b in full:
            if w+a > W or c+b > C: want = e; break
            w += a; c += b
        r, p, _ = go(ID, 2, W, C); got = r[0] if r[0] == 'return' else r[1]
        wrong += (got, p) != (want, (w, c)); kinds[got] = kinds.get(got, 0)+1
check('grants with a wrong stop or paid pair', wrong, 0); print('     endings by kind', kinds)
print('C. count not a natural, huge count, body with no matching rule, nested')
check('count ()', go(ID, ())[:2], (('return',('option',0)), (4,0)))
r, p, _ = go(ID, 2**100, 1000, 1000); check('count 2^100', (r[0], r[1], p), ('stop','table.reserve',(2,0)))
r, p, m = go({'main': (['n'], ('table','i','n',('f','i'))), 'f': (['x'],'nomatch')}, 1); check('no rule at i=0', (r, p), (('failure','f'),(8,3)))
r, p, m = go({'main': (['n'], ('table','i','n',('table','j','i','j')))}, 2); check('nested n=2', (r[1], p), (((),(0,)),(20,9)))
print('     events', m.log)
print('D. two counts of one size, two quotes: the quote reads the digits of n and nobody has paid for it')
for n in (2,3): print('     n=%d, bits %d, grant (5,4):' % (n, bits(n)), *go(ID, n, 5, 4)[:2])
a, b = go(ID, 2, 5, 4), go(ID, 3, 5, 4); check('n=2 passes the reserve, n=3 does not', (a[0][1], b[0][1]), ('table.index','table.reserve'))
print('     with the PROPOSED event (h(n)+1,0) first: n=0', go(ID,0,count_event=True)[1], ' n=2', go(ID,2,count_event=True)[1], ' n=3', go(ID,3,count_event=True)[1], ' ()', go(ID,(),count_event=True)[1])
print('E. live cells (blocks only, no frames): the bound let go after the reserve, or kept to the end')
EB = {'main': (['x'], ('table','i',('add','x','x'),'i'))}
for x in (1, 2, 8): print('     table i < add(x,x) of i, x=%d: peak' % x, go(EB,x,keep_bound=False)[2].peak, 'or', go(EB,x)[2].peak)
check('they differ at x=1', (go(EB,1,keep_bound=False)[2].peak, go(EB,1)[2].peak), (5,7))
print('F. the unpaid last test and clearing: digit steps per paid work, worst of n=0..199, 1000, 5000')
def steps(n): # generous: quote bits n; clear n+1 now and again at a stop; each turn compare 2 bits(n), advance and copy 2 bits(i)+1; last test 2 bits(n)
    return bits(n) + 2*(n+1) + sum(2*bits(n)+2*bits(i)+1 for i in range(n)) + 2*bits(n)
def paid(n): return n+1+sum(1+bits(i) for i in range(n))
q = max((steps(n)/paid(n), n) for n in list(range(200))+[1000,5000]); print('     largest steps/paid', q)
print('G. prefix sums of a row of n ones, (work, construction)')
for n in (4,8,16,32,64):
    x = (1,)*n; c, t = go(P_CARRY, x), go(P_TABLE, x); assert flat(c[0][1]) == t[0][1] == tuple(range(1,n+1))
    print('     n=%d carried chain' % n, c[1], ' table alone', t[1])
print('checks failed:', bad); sys.exit(bad > 0)
