"""chunks.py DIR0423 STARTS IMAGE: (1) the literal job list of every whole start is the full list; (2) parts of a run about different objects all answer 1, for no program joins them."""
import sys, json
sys.dont_write_bytecode = True; sys.path.append(sys.argv[1]); sys.path.append(__file__.rsplit('/', 2)[0])
import checkers as ch, ev
from objects import *
bad = 0
for key, n, extra in (('0423-petersen-full', 10, 0), ('0423-square-full', 21, 1), ('0423-sylvester-full', 32, 0), ('0423-hoffman-full', 50, 0), ('larger-square41', 41, 1), ('larger-sylvester64', 64, 0)):
    d = json.load(open(f'{sys.argv[2]}/{key}.json')); p = d['pool']; f = lambda k: p[k] if type(p[k]) is int else tuple(map(f, p[k][1]))
    lits = {f(s[1]) for s in d['program']['definitions']['loop']['sites'].values() if s[0] == 'literal'}; jobs = next(x for x in lits if type(x) is tuple)
    want = {(0, i, 0) for i in range(n)} | {(1, i, j) for i in range(n) for j in range(i+1, n)} | ({(2, 0, 0)} if extra else set())
    ok = set(jobs) == want and len(jobs) == len(want) and len(jobs) in lits; bad += not ok; print(key, 'jobs', len(jobs), 'exactly the full list' if ok else 'WRONG')
T = tiling(); small = []; x = y = 0
for s in range(1, 22):
    if x+s > 112: x = 0; y += 22
    small.append((x, y, s)); x += s
J = ch.duties('square'); r = []
for v, (a, b) in ((tuple(small), (0, 116)), (tuple(small), (116, 231)), (T, (231, 232))):
    d = ch.document('square', v, J[a:b], f'part{a}'); c, o, e, _ = ev.run(sys.argv[3], d); r.append(ev.last(o)['projection']['result'])
print('squares of sides 1..21 that cover', sum(s*s for s in range(1, 22)), 'of 12544: parts [0:116], [116:231] of it, part [231:232] of the true tiling: answers', r, '; is it a tiling:', square(tuple(small), 21, 112))
print('BAD', bad)
