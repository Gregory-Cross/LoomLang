"""Wrong certificates and right ones, against the statement. usage: attack.py DELIVERY MODE
MODE model I/N: slice I of N of all starts on the interpreter (prices from EDITION.md). MODE real I/N: slice I of N of the chosen starts on the evaluator:
answer, work, construction and number of events must equal the interpreter's, and the kind must equal the statement's."""
import sys, random
from lib import *
import json; from collections import Counter
PROG = json.load(open(sys.argv[1] + '/PROGRAM.json'))
P = {k: gen(v) if v else ((0,),) for k, v in {'C1': None, 'C2': [(1,0)], 'C3': [(1,2,0)], 'C4': [(1,2,3,0)], 'V4': [(1,0,2,3),(0,1,3,2)],
     'C5': [(1,2,3,4,0)], 'C6': [(1,2,3,4,5,0)], 'S3': [(1,2,0),(1,0,2)], 'D8': [(1,2,3,0),(2,1,0,3)]}.items()}
idm = lambda n: tuple(range(n))
F = []                       # (family, input)
def put(f, *x): F.append((f, x))
def swap(v, i, a): return v[:i] + (a,) + v[i + 1:]
rnd = random.Random(346)
# 1 every table on 2 labels, every 3-table with unit row, all inverse vectors, both modes, with the identity map
for t in itertools.product(range(2), repeat=4):
    T = (t[:2], t[2:])
    for inv in itertools.product(range(2), repeat=2):
        for g, w in (((1,), ((0,0,0),(1,0,0))), ((), ((0,0,0),(1,0,0))), ((0,1), ((0,0,0),(1,0,1)))):
            for m in (0, 1): put('all tables n=2', (T, inv, g, w), (T, inv, g, w), m, iso((0, 1)))
for t in itertools.product(range(3), repeat=4):
    T = ((0,1,2), (1,)+t[:2], (2,)+t[2:])
    for inv in itertools.product(range(3), repeat=3):
        for m in (0, 1): A = (T, inv, (1,), ((0,0,0),(1,0,0),(2,1,0))); put('all unital magmas n=3', A, A, m, iso(idm(3)))
for t in itertools.product(range(3), repeat=9):          # every magma: only without unit 0 here, one inverse vector
    T = (t[:3], t[3:6], t[6:])
    if T[0] != (0,1,2) or tuple(r[0] for r in T) != (0,1,2): A = (T, (0,2,1), (1,), ((0,0,0),(1,0,0),(2,1,0))); put('all other magmas n=3', A, A, 0, iso(idm(3)))
# 2 every loop of order 4 and 5 with unit 0, best inverse vector (right inverse), words built from the table itself
def loops(n):
    T = [[(i or j) if not (i and j) else None for j in range(n)] for i in range(n)]
    cells = [(i, j) for i in range(1, n) for j in range(1, n)]
    def go(c):
        if c == len(cells): yield tuple(map(tuple, T)); return
        i, j = cells[c]
        for v in range(n):
            if v not in T[i][:j] and all(T[a][j] != v for a in range(i)): T[i][j] = v; yield from go(c + 1)
    yield from go(0)
for n in (4, 5):
    for T in loops(n):
        for m in (0, 1): A = cert(T); put(f'all loops n={n}', A, A, m, iso(idm(n)))
# all loops of order 6 whose inverses are two-sided: only associativity can refuse them
for T in loops(6):
    if all(T[T[i].index(0)][i] == 0 for i in range(6)): A = cert(T); put('two-sided-inverse loops n=6', A, A, 1, iso(idm(6)))
# 3 commutative / idempotent monoids and other unital, associative, no inverses
for name, op in (('max', max), ('and', lambda a, b: 3 if 0 not in (a, b) and a != b else a or b)):
    T = tuple(tuple(op(a, b) for b in range(4)) for a in range(4)); A = (T, (0,)*4, (1,2,3), ((0,0,0),(1,0,0),(2,0,1),(3,0,2)))
    for m in (0, 1): put('monoids', A, A, m, iso(idm(4)))
# 4 bad shapes and entries, at every place of a good certificate
bad = [10**40, 2**70, 4, E, NONE, TRUE, FALSE, ISO, iso(0), (0,), (0,1,2), (0,1,2,3,0), ((0,),), C('order', 1, E)]
def places(v, path=()):
    yield path
    if ist(v):
        for i, a in enumerate(v): yield from places(a, path + (i,))
    elif isinstance(v, C): yield from places(v.payload, path + ('p',))
def setat(v, p, a):
    if not p: return a
    if p[0] == 'p': return C(v.name, v.tag, setat(v.payload, p[1:], a))
    return swap(v, p[0], setat(v[p[0]], p[1:], a))
def at(v, p):
    for i in p: v = v.payload if i == 'p' else v[i]
    return v
good = []
for a, b, c in (('C2','C2',iso((0,1))), ('C3','C3',iso((0,2,1))), ('C4','V4',non(2,1,3)), ('S3','C6',non(6,0,2)), ('S3','S3',iso(idm(6)))):
    for m in (0, 1): good.append((cert(P[a]), cert(P[b]), m, c))
for x in good:
    put('good', *x)
    for p in places(x):
        if not p: continue
        for a in bad: F.append(('foreign value at one place', setat(x, p, a)))
        v = at(x, p)
        if ist(v):
            F.append(('one item more', setat(x, p, v + (0,)))); F.append(('one item more', setat(x, p, v + v[-1:])))
            if v: F.append(('one item less', setat(x, p, v[:-1]))); F.append(('one item less', setat(x, p, v[1:])))
        if isn(v):
            for a in range(7):
                if a != v: F.append(('another natural at one place', setat(x, p, a)))
for v in bad + [0, 1]: F.append(('whole input foreign', v))
for x in good[:4]:
    F.append(('five parts', x + (0,))); F.append(('three parts', x[:3])); F.append(('mode', x[:2] + (2,) + x[3:]))
# 5 order 0, order 1, different orders
Z = (E, E, E, E); I = cert(P['C1'])
for m in (0, 1):
    for c in (iso(E), non(1, 0, 1), non(0, 0, 1)): put('order 0', Z, Z, m, c)
    for c in (iso((0,)), iso(E), iso((1,)), non(1, 1, 0), non(1, 0, 1), non(1, 1, 1), non(2, 0, 1), non(0, 0, 1)): put('order 1', I, I, m, c)
    for a, b in (('C1','C2'), ('C2','C1'), ('C2','C4'), ('C4','S3'), ('S3','C3')):
        A, B = cert(P[a]), cert(P[b]); n = max(len(A[0]), len(B[0]))
        cnt = lambda G, k: sum(order_of(G[0], i) == k for i in range(len(G[0])))
        for k in range(1, n + 1): put('different orders, true counts', A, B, m, non(k, cnt(A, k), cnt(B, k)))
        for q in (len(A[0]), len(B[0])): put('different orders, map', A, B, m, iso(tuple(i % min(len(A[0]), len(B[0])) for i in range(q))))
# 6 every map between groups of order 4 (4^4), every bijection fixing 0 or not for order 6
for a, b in (('C4','C4'), ('V4','V4'), ('C4','V4')):
    for f in itertools.product(range(4), repeat=4): put('all maps n=4', cert(P[a]), cert(P[b]), 0, iso(f))
for a, b in (('S3','S3'), ('C6','S3'), ('C6','C6')):
    for f in itertools.permutations(range(6)): put('all bijections n=6', cert(P[a]), cert(P[b]), 1, iso(f))
# 7 every count claim (k, a, b) up to n+1
for a, b in (('C4','V4'), ('V4','C4'), ('C4','C4'), ('C6','S3')):
    n = len(P[a])
    for k, u, v in itertools.product(range(n + 2), repeat=3): put('all count claims', cert(P[a]), cert(P[b]), 1, non(k, u, v))
# 8 generator lists: every word list of the format for n=3 with one or two generators; right but unusual ones
T3 = P['C3']; ok3 = cert(T3)
for g in ((1,), (2,), (), (1,2), (2,1), (0,1), (1,1), (0,), (0,1,2), (1,2,0,1)):
    for r1 in itertools.product(range(3), range(3), range(3)):
        for r2 in itertools.product(range(3), range(3), range(3)):
            put('all word lists n=3', (T3, ok3[1], g, ((0,0,0), r1, r2)), ok3, 1, iso(idm(3)))
# generator lists that do not generate, with the associativity fault hidden from the generator: loops of order 6 that are no groups
# although (ab)g = a(bg) holds for the one generator g; every word list whose parents are right but whose elements repeat
hid = 0
for T in loops(6):
    r = range(6)
    if hid < 40 and all(T[T[i].index(0)][i] == 0 for i in r) and not is_group(T, 6):
        for g in range(1, 6):
            if all(T[T[i][j]][g] == T[i][T[j][g]] for i in r for j in r):
                hid += 1; inv = tuple(q.index(0) for q in T); B = cert(T)
                for ps in itertools.product(*[range(i) for i in range(1, 6)]):
                    w = [(0, 0, 0)]
                    for p in ps: w.append((T[w[p][0]][g], p, 0))
                    put('hidden fault', (T, inv, (g,), tuple(w)), (T, inv, (g,), tuple(w)), 1, iso(idm(6)))
assert hid, 'no start selected'
# 9 right certificates: random relabellings, other generators
for nme, T in P.items():
    n = len(T)
    for _ in range(12):
        p = (0,) + tuple(rnd.sample(range(1, n), n - 1)); U = rename(T, p); g = rnd.sample(range(n), rnd.randint(0, min(3, n)))
        for m in (0, 1): put('right: relabelled', cert(T, g), cert(U), m, iso(p))
if __name__ == '__main__':
    if sys.argv[2] == 'model':
        tab = Counter(); wrong = 0; i, N = map(int, sys.argv[3].split('/'))
        for f, x in F[i::N]:
            v = run_model(PROG, x)[0]; k = kind(v); t = truth(x); tab[f, t, k, show(v)] += 1
            if k != t:
                wrong += 1
                if wrong < 4: print('DIFFERS', f, x, t, k)
        for r, c in sorted(tab.items()): print(*r, c, sep='\t')
        print('starts', len(F[i::N]), 'of', len(F), 'differ', wrong); sys.exit(bool(wrong))
    i, N = map(int, sys.argv[3].split('/')); per = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    groups = {}
    for f, x in F: groups.setdefault((f, truth(x)), []).append(x)
    pick = []
    for key, xs in groups.items(): pick += [(key[0], x) for x in random.Random(1).sample(xs, min(per, len(xs)))]
    tab = Counter(); wrong = 0; skipped = 0
    for f, x in pick[i::N]:
        a = run_real(PROG, x); b = run_model(PROG, x); same = (a[0],) + a[1:] == (show(b[0]),) + b[1:]
        if kind(a[0]) != truth(x) or not same: wrong += 1; print('DIFFERS', f, str(x)[:300], a, b)
        tab[truth(x), a[0]] += 1
    print(sys.argv[3], dict(tab), 'differ', wrong); sys.exit(bool(wrong))
