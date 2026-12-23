"""attack.py DIR0423 [IMAGE]: wrong and right certificates against the four programs of 0423 (own objects, own checkers).
Without IMAGE every case runs on price.py; with IMAGE also on the evaluator: answer and price must agree.
Also: which guards of the programs do the contributor's own wrong certificates need? (one guard deleted at a time)"""
import sys, json, random, collections
sys.dont_write_bytecode = True; sys.path.append(sys.argv[1])
import checkers as ch, price
from objects import *
image = sys.argv[2] if len(sys.argv) > 2 else None
if image: sys.path.append(__file__.rsplit('/', 2)[0]); import ev
rnd = random.Random(20261223)
P, HS, S, T = petersen(), hoffman(), sylvester(5), tiling()
truth = dict(petersen=lambda v: moore(v, 10, 3), hoffman=lambda v: moore(v, 50, 7), sylvester=lambda v: hadamard(v, 32), square=lambda v: square(v, 21, 112))
def put(m, i, j, x): m = [list(r) for r in m]; m[i][j] = x; return tuple(map(tuple, m))
def sym(m, i, j, x): return put(put(m, i, j, x), j, i, x)
def shuffled(m, cols=True):
    p = list(range(len(m))); rnd.shuffle(p); return relabel(m, p) if cols else tuple(m[i] for i in p)
star = mat(10, lambda i, j: (i == 0) != (j == 0))
friend = mat(10, lambda i, j: i != j and (i//5 == j//5) and (i-j) % 5 in (1, 4))  # two 5-cycles
asym = tuple(tuple(int(j in s) for j in range(10)) for s in ((1,2,3),(0,4,5),(0,6,7),(0,8,9),(1,6,8),(1,7,9),(2,4,9),(3,4,8),(2,5,7),(3,5,6)))
prism = mat(10, lambda i, j: (i//5 == j//5 and (i-j) % 5 in (1, 4)) or abs(i-j) == 5)
hd = lambda R, *a: tuple(R[:len(R)])
corner = tuple((0, 0, r[2]) for r in T)
small = []; x = y = 0
for s in range(1, 22):
    if x+s > 112: x = 0; y += 22
    small.append((x, y, s)); x += s
small = tuple(small)
def grid():  # 21 squares of repeated sides tiling 112x112: 84 = 2*42, 28 = 2*14 = 21+7
    R = [(a, b, 42) for a in (0, 42) for b in (0, 42)]; C = [(84, 28*i) for i in range(4)]+[(28*i, 84) for i in range(3)]
    R += [(C[0][0]+a, C[0][1]+b, 14) for a in (0, 14) for b in (0, 14)]
    x, y = C[1]; R += [(x, y, 21)]+[(x+21, y+7*i, 7) for i in range(4)]+[(x+7*i, y+21, 7) for i in range(3)]
    return tuple(R+[(x, y, 28) for x, y in C[2:]])
W = {'petersen': dict(loop=put(P, 3, 3, 1), all_loops=tuple(tuple(1 if i == j else x for j, x in enumerate(r)) for i, r in enumerate(P)), star=star, two_cycles=friend, pentagonal_prism=prism, asymmetric=asym,
        one_way_edge=put(P, 0, 1, 0), entry2=sym(P, 0, 1, 2), row_long=tuple(r+(0,) for r in P), one_row_long=P[:4]+(P[4]+(1,),)+P[5:], row_short=P[:9]+(P[9][:9],), extra_row=P+((0,)*10,), row_missing=P[:9], repeated_row=P[:9]+(P[8],),
        empty=(), number=7, tuple_entry=sym(P, 0, 1, ()), tuple_entry1=sym(P, 0, 1, (1,)), row_number=P[:9]+(3,), complement=mat(10, lambda i, j: i != j and not P[i][j]), huge=put(P, 0, 1, 10**30), zero=mat(10, lambda i, j: 0)),
     'hoffman': dict(loop=put(HS, 49, 49, 1), one_way_edge=put(HS, 49, HS[49].index(1), 0), entry2=sym(HS, 48, 49, 2), row_long=HS[:49]+(HS[49]+(1,),), extra_row=HS+(HS[0],), five_petersen=mat(50, lambda i, j: i//10 == j//10 and P[i % 10][j % 10])),
     'sylvester': dict(entry2_column=tuple((r[0], (2, 1)[r[1]])+r[2:] for r in S), row_long=tuple(r+(0,) for r in S), one_flip=put(S, 31, 31, 1-S[31][31]), repeated_row=S[:31]+(S[0],), extra_row=S+(S[0],), row_missing=S[:31], tuple_entry=put(S, 31, 31, ()), entry_neg_like=put(S, 0, 0, 3), ones=((1,)*32,)*32),
     'square': dict(zero_side=T[:20]+((0, 0, 0),), overlap_all_at_corner=corner, area_missing=small, equal_sides=grid(), outside_x=tuple((x+200, y, s) if i == 5 else (x, y, s) for i, (x, y, s) in enumerate(T)), outside_y=tuple((x, y+200, s) if i == 5 else (x, y, s) for i, (x, y, s) in enumerate(T)),
        swapped_two=tuple((T[1][0], T[1][1], T[0][2]) if i == 0 else (T[0][0], T[0][1], T[1][2]) if i == 1 else r for i, r in enumerate(T)), row_long=T[:20]+(T[20]+(0,),), row_short=T[:20]+(T[20][:2],), extra_square=T+((0, 0, 1),), missing=T[:20], repeated=T[:20]+(T[0],), tuple_side=T[:20]+((T[20][0], T[20][1], (33,)),), tuple_x=T[:20]+(((), T[20][1], 33),), huge=T[:20]+((10**40, T[20][1], 33),), empty=())}
iso = lambda f: tuple(f(x, y, s) for x, y, s in T)
R = {'petersen': {'P(5,2)': P, 'theirs': ch.certificates()['petersen'], **{f'shuffle{i}': shuffled(P) for i in range(4)}},
     'hoffman': {'triples_planes': HS, 'theirs': ch.certificates()['hoffman'], 'shuffle': shuffled(HS)},
     'sylvester': {'theirs': S, 'paley31': paley(31), 'rows_shuffled': shuffled(S, False), 'transposed_paley': tuple(zip(*paley(31))), 'complement': tuple(tuple(1-x for x in r) for r in S)},
     'square': {'theirs': T, 'rows_shuffled': shuffled(T, False), 'mirror': iso(lambda x, y, s: (112-x-s, y, s)), 'transpose': iso(lambda x, y, s: (y, x, s)), 'turn': iso(lambda x, y, s: (y, 112-x-s, s))}}
REFUSED_RIGHT = [('square', 'scaled by 2 (side 224)', tuple((2*x, 2*y, 2*s) for x, y, s in T)), ('petersen', 'the 5-cycle (n=5, d=2)', mat(5, lambda i, j: (i-j) % 5 in (1, 4))), ('sylvester', 'order 16', sylvester(4))]
bad = 0
def case(name, key, v, want):
    global bad
    d = ch.document(name, v, ch.duties(name), 'x'); a = price.run(d); ok = (a[0] == 1 and type(a[0]) is int) == want; s = ''
    if image:
        if a[1] < 1200000:
            c, o, e, sec = ev.run(image, d, limit=300); l = [json.loads(x) for x in o.splitlines()[-1:]+[x for x in o.splitlines() if b'"kind":"private-event"' in x][-1:]] if c == 0 else None
            if l: r = l[0]['projection'].get('result'); same = (r == a[0] or type(a[0]) is not int and r != 1) and l[1]['committed_pair'] == list(a[1:3]); s = f' machine {r} {l[1]["committed_pair"]}'+('' if same else ' DIFFERS'); ok &= same
            else: s = f' machine exit {c} {e[:80]}'; ok = False
        else: s = ' machine NOT RUN (record over 500 MB)'
    bad += not ok; print(('ok  ' if ok else 'BAD '), name, key, 'accepted' if a[0] == 1 else f'refused ({a[0]})', a[1:], s, flush=True)
for name in W:
    f = truth[name]
    for k, v in W[name].items(): assert not f(v), k; case(name, 'wrong '+k, v, False)
    for k, v in R[name].items(): assert f(v), k; case(name, 'right '+k, v, True)
for name, k, v in REFUSED_RIGHT: case(name, 'right in itself, other size: '+k, v, False)
# random damage, model only: program against own checker
n = collections.Counter()
for name, good, k in () if image else (('petersen', P, 2500), ('sylvester', S, 100), ('square', T, 2500), ('hoffman', HS, 15)):
    d = ch.document(name, good, ch.duties(name), 'x')
    for _ in range(k):
        v = [list(r) for r in shuffled(good, name in ('petersen', 'hoffman'))]
        for _ in range(rnd.choice((0, 1, 1, 2, 4))):
            i = rnd.randrange(len(v)); j = rnd.randrange(len(v[i])); x = rnd.choice((0, 1, 2)) if name != 'square' else max(0, v[i][j]+rnd.choice((-2, -1, 0, 1, 2)))
            v[i][j] = x
            if name in ('petersen', 'hoffman') and rnd.random() < .8: v[j][i] = x
        v = tuple(map(tuple, v)); a = price.run(d, v)[0] == 1; t = truth[name](v); n[name, t, a] += 1; bad += a != t
print('random damage (object, true, accepted):', dict(n))
# deleted guards
real = ch.All
G = {'graph': [('row length', (1, 0)), ('zero diagonal', (1, 1)), ('degree', (1, 2)), ('symmetry', (2, 0)), ('edge + common = 1', (2, 1))],
     'sylvester': [('row length', (1, 0)), ('entries are bits', (1, 1))],
     'square': [('three fields', (1, 0)), ('side > 0', (1, 1)), ('x bound', (1, 2)), ('y bound', (1, 3)), ('sides differ', (2, 0)), ('disjoint', (2, 1))]}
def switch(v, old, new):
    for i, j in old: v = sym(v, i, j, 0)
    for i, j in new: v = sym(v, i, j, 1)
    return v
C = ch.certificates(); SW = {'petersen': switch(C['petersen'], [(0,7),(1,5)], [(0,1),(7,5)])}
print('one guard deleted: how many of the contributor\'s wrong certificates are then accepted; which of mine')
class M:  # rebuild a builder with a guard of the main conjunctions deleted
    def __init__(s, pick): s.pick = pick; s.k = 0
    def __call__(s, *a): s.k += 1; return s.inner(*[x for i, x in enumerate(a) if (s.k, i) != s.pick])
    def inner(s, *a): return ch.L(1) if not a else ch.If(a[0], ch.L(1), (1,), s.inner(*a[1:]), ch.L(0))
for name in ('petersen', 'sylvester', 'square'):
    theirs = list(ch.wrongs(name, C[name]))+([SW[name]] if name in SW else [])
    for g, pick in G['graph' if name == 'petersen' else name]:
        ch.All = M(pick)
        d = ch.document(name, C[name], ch.duties(name), 'x'); ch.All = real
        assert price.run(d)[0] == 1
        mine = [k for k, v in W[name].items() if price.run(d, v)[0] == 1]; th = sum(price.run(d, v)[0] == 1 for v in theirs)
        print(f'  {name}: without "{g}": theirs {th} of {len(theirs)}; mine {mine}')
print('BAD cases:', bad)
