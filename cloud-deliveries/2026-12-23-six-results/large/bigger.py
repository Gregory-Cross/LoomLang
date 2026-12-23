"""bigger.py LAB STARTS [IMAGE]: the four larger starts of 0426 against own checkers; attack on the compact loop programs (small sizes against own exhaustive answer; IMAGE for a sample)."""
import sys, json, random, itertools
sys.dont_write_bytecode = True; lab, sd = sys.argv[1:3]; sys.path[1:1] = []; sys.path.append(lab+'/delivery')
import price, stream as s, larger as g
from objects import *
image = sys.argv[3] if len(sys.argv) > 3 else None
if image: sys.path.append(__file__.rsplit('/', 2)[0]); import ev
rnd = random.Random(20261223)
D = {k: json.load(open(f'{sd}/larger-{k}.json')) for k in ('square41', 'sylvester64', 'W4col5-354', 'S6-481')}
def value(d):
    f = lambda k: d['pool'][k] if type(d['pool'][k]) is int else tuple(map(f, d['pool'][k][1])); return f(d['admissions']['input'])
def schur(c, n, r): return type(c) is tuple and len(c) == n and all(nat(x) and x < r for x in c) and not any(c[a-1] == c[b-1] == c[a+b-1] for a in range(1, n) for b in range(1, n-a+1))
def waerden(c, n, r, l): return type(c) is tuple and len(c) == n and all(nat(x) and x < r for x in c) and not any(len(set(c[a:a+l*d:d])) == 1 for d in range(1, n) for a in range(0, n-(l-1)*d))
v = {k: value(d) for k, d in D.items()}; bad = 0
R = v['square41']; print('square41 tiling', square(R, 41, 12544), 'sides', min(r[2] for r in R), max(r[2] for r in R), 'proper sub-rectangles (x0,y0,x1,y1,squares)', rectangles(R))
print('sylvester64', hadamard(v['sylvester64'], 64), 'is popcount(i&j) mod 2:', v['sylvester64'] == sylvester(6))
print('S6-481', schur(v['S6-481'], 481, 6), 'W4col5-354', waerden(v['W4col5-354'], 354, 4, 5))
def program(d, val): return price.run(d, val)[0]
one = {'square41': lambda a: a == 1, 'sylvester64': lambda a: a == 1}
want = {'square41': lambda x: square(x, 41, 12544), 'sylvester64': lambda x: hadamard(x, 64)}
def move(x, i, j, y): x = [list(r) for r in x]; x[i][j] = y; return tuple(map(tuple, x))
W = {'square41': [move(R, 0, 0, 1), move(R, 40, 2, R[40][2]+1), move(R, 7, 2, 0), R[:40]+(R[0],), R+((0, 0, 1),), R[:40], tuple((0, 0, r[2]) for r in R), move(R, 5, 1, R[5][1]+20000)],
     'sylvester64': [move(v['sylvester64'], 63, 63, 1-v['sylvester64'][63][63]), v['sylvester64'][:63]+(v['sylvester64'][0],), tuple((r[0], (2, 1)[r[1]])+r[2:] for r in v['sylvester64'])]}
for k in W:
    a = [program(D[k], x) for x in W[k]]; t = [want[k](x) for x in W[k]]; bad += any(x == 1 for x in a) or any(t); print(k, 'wrong ones', a)
print(' square41 with rows shuffled', program(D['square41'], tuple(rnd.sample(R, 41))), flush=True)
# compact loops: every colouring of small sizes and random ones, against the own checker
import collections
C = collections.Counter(); docs = []
for kind, r, l, ns in (('schur', 1, 3, (1, 2)), ('schur', 2, 3, (1, 2, 3, 4, 5)), ('schur', 3, 3, (6, 13)), ('vdw', 2, 3, (3, 5, 8, 9)), ('vdw', 2, 4, (10, 11)), ('vdw', 3, 3, (7, 20)), ('vdw', 2, 5, (17, 29))):
    for n in ns:
        d = s.e3.make_start(g.compact_graph(kind, n, r, l), [0]*n, max(n+1, r+2), f'{kind}{n}'); f = (lambda c: schur(c, n, r)) if kind == 'schur' else lambda c: waerden(c, n, r, l)
        allc = list(itertools.product(range(r+1), repeat=n)) if (r+1)**n <= 2500 else [tuple(rnd.randrange(r+(rnd.random() < .02)) for _ in range(n)) for _ in range(500)]
        if (kind, n, r) == ('schur', 13, 3): b = s.witness.S3; allc += [tuple((x+1) % 3 if i == j else x for i, x in enumerate(b)) for j in range(13)]+[tuple(b)]
        for c in allc: a = program(d, c); a = a == price.Case('color_result', 0); t = f(c); C[kind, t, a] += 1; bad += a != t
        for c in (allc[0]+(0,), allc[0][:-1], 5, allc[0][:-1]+((),)): bad += program(d, c) == price.Case('color_result', 0)
        c = rnd.choice(allc); docs.append((s.e3.make_start(g.compact_graph(kind, n, r, l), list(c), max(n+1, r+2), f'{kind}{n}'), f(c)))
print('compact loops (kind, true, accepted):', dict(C))
for k, (n, r, l, chk) in {'W4col5-354': (354, 4, 5, waerden), 'S6-481': (481, 6, 3, None)}.items():
    b = v[k]; acc = 0; tr = 0
    for _ in range(12):
        i = rnd.randrange(n); c = b[:i]+((b[i]+1+rnd.randrange(r-1)) % r,)+b[i+1:]; t = schur(c, n, r) if chk is None else waerden(c, n, r, l); a = program(D[k], c) == price.Case('color_result', 0); bad += a != t; acc += a; tr += t
    print(k, '12 random single changes: still true', tr, 'accepted', acc)
if image:
    same = 0
    for d, t in docs:
        c, o, e, _ = ev.run(image, d); L = o.splitlines(); a = price.run(d); x = json.loads([l for l in L if b'"private-event"' in l][-1])['committed_pair']; r = json.loads(L[-1])['projection']['result']; ok = x == list(a[1:3]) and r.startswith(str(a[0])) and (r.startswith('color_result.0')) == t; same += ok; bad += not ok
    print('compact loops on the machine: answer and price as mine', same, 'of', len(docs))
# the flat programs that were not launched
E = s.e3
for kind, n, r, l in (('schur', 481, 6, 3), ('vdw', 354, 4, 5)):
    d = E.make_start(E.lower_graph(kind, n, r, l), list(v['S6-481' if kind == 'schur' else 'W4col5-354']), max(n, r+2), 'flat'); b = len(E.raw(d)); print('flat', kind, n, 'patterns', sum(1 for _ in E.patterns(kind, n, l)), 'root visits', g.offered_literal_visits(d), 'bound 100000; document bytes', b, 'reader limit 8000000', 'EXCEEDED' if b > 8000000 else '')
    if image and b <= 8000000: c, o, e, t = ev.run(image, d, limit=300); print('   machine: exit', c, o[-300:], e[:300], round(t, 1))
print('BAD', bad)
