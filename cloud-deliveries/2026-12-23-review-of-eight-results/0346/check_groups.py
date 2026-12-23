"""Mathematics of GROUPS.json, GROUP-ORDERS.tsv: usage check_groups.py DELIVERY. Also counts all groups of order n<=7 by search."""
import sys, json, csv, itertools; from collections import Counter
from lib import *
D = sys.argv[1]; G = {k: parsed(v) for k, v in json.load(open(D + '/GROUPS.json')).items()}
cycle = lambda n, *cs: tuple(next((c[(c.index(i) + 1) % len(c)] for c in cs if i in c), i) for i in range(n))
mine = {f'C{n}': cyc(n) for n in range(1, 13)}
q = [cycle(8, (0,1,2,3), (4,7,6,5)), cycle(8, (0,4,2,6), (1,5,3,7))]
mine.update(V4=gen([cycle(4,(0,1)),cycle(4,(2,3))]), S3=gen([cycle(3,(0,1,2)),cycle(3,(0,1))]),
 C4xC2=gen([cycle(6,(0,1,2,3)),cycle(6,(4,5))]), C2cubed=gen([cycle(6,(0,1)),cycle(6,(2,3)),cycle(6,(4,5))]),
 D8=gen([cycle(4,(0,1,2,3)),cycle(4,(0,2))]), Q8=gen(q), C3xC3=gen([cycle(6,(0,1,2)),cycle(6,(3,4,5))]),
 D10=gen([cycle(5,(0,1,2,3,4)),cycle(5,(1,4),(2,3))]), C6xC2=gen([cycle(8,(0,1,2,3,4,5)),cycle(8,(6,7))]),
 D12=gen([cycle(6,(0,1,2,3,4,5)),cycle(6,(1,5),(2,4))]), A4=gen([cycle(4,(0,1,2)),cycle(4,(0,1),(2,3))]),
 Dic3=gen([cycle(7,(0,1,2)),cycle(7,(0,1),(3,4,5,6))]), C4xC4=gen([cycle(8,(0,1,2,3)),cycle(8,(4,5,6,7))]),
 Q8xC2=gen([a+(8,9) for a in q]+[cycle(10,(8,9))]))
def prof(T): return Counter(order_of(T, x) for x in range(len(T)))
def find_iso(S, T):
    n = len(S)
    if len(T) != n or prof(S) != prof(T): return None
    g = cert(S)[2]; w = cert(S)[3]
    for im in itertools.product(range(n), repeat=len(g)):
        m = {0: 0}
        for e, p, k in w[1:]: m[e] = T[m[w[p][0]]][im[k]]
        if len(set(m.values())) == n and all(m[S[i][j]] == T[m[i]][m[j]] for i in range(n) for j in range(n)): return m
bad = 0
for k, v in G.items():
    n = len(v[0]); ok = is_group(v[0], n)
    if k in ('loop10', 'quasi5'): print(k, 'group:', ok, 'latin:', all(len(set(r)) == n for r in v[0]) and all(len(set(c)) == n for c in zip(*v[0]))); bad += ok; continue
    if not (ok and good_part(v, n, 1) and find_iso(v[0], mine[k.removesuffix('-r')])): bad += 1; print('BAD', k)
print(len(G), 'entries; bad', bad)
for r in csv.DictReader(open(D + '/GROUP-ORDERS.tsv'), delimiter='\t'):
    T = mine[r['name']]; n = len(T); ab = all(T[i][j] == T[j][i] for i in range(n) for j in range(n))
    want = (str(n), {str(a): b for a, b in prof(T).items()}, str(ab), str(len(G[r['name']][2])))
    got = (r['n'], json.loads(r['order_counts']), r['commutative'], r['generators'])
    if want != got: print('TSV BAD', r, want); bad += 1
small = [k for k in mine if len(mine[k]) <= 12]
pairs = [(a, b) for a, b in itertools.combinations(small, 2) if len(mine[a]) == len(mine[b])]
print('classes per order', [sum(len(mine[k]) == n for k in small) for n in range(1, 13)], 'pairs', len(pairs), 'pairs with equal profile', sum(prof(mine[a]) == prof(mine[b]) for a, b in pairs))
print('order 16 pair: equal profile', prof(mine['C4xC4']) == prof(mine['Q8xC2']), 'isomorphic', find_iso(mine['C4xC4'], mine['Q8xC2']) is not None)
# search: every group table with identity 0, n<=6 (Latin squares row by row), then classes up to isomorphism
for n in range(1, 7):
    found = []
    T = [[None] * n for _ in range(n)]
    for i in range(n): T[0][i] = T[i][0] = i
    cells = [(i, j) for i in range(1, n) for j in range(1, n)]; tot = [0, 0]
    def go(c):
        if c == len(cells):
            tot[0] += 1; t = tuple(map(tuple, T))
            if is_group(t, n):
                tot[1] += 1
                if not any(find_iso(t, s) for s in found): found.append(t)
            return
        i, j = cells[c]
        for v in range(n):
            if v not in T[i][:j] and all(T[a][j] != v for a in range(i)): T[i][j] = v; go(c + 1)
        T[i][j] = None
    def clean():
        for i, j in cells: T[i][j] = None
    # T[i][:j] only looks left, T[a][j] only up, so stale cells do no harm
    go(0); print('order', n, 'loops', tot[0], 'group tables', tot[1], 'classes', len(found))
sys.exit(bool(bad))
