"""One-place changes of the author's program: which ones would the two runs not notice? usage: mutants.py RED BLUE
Each mutant runs on both tables (my interpreter). 'silent' = 1 and 1. Silent ones are compared with the truth on a battery of other graphs, and by price."""
import sys, json, itertools as I, random, collections, interp
R, B = (json.load(open(f)) for f in sys.argv[1:]); D = R['program']['definitions']; TR, TB = interp.pool(R)['graph'], interp.pool(B)['graph']
def mut():
    for d, f in D.items():
        binders = [d + '.' + p for p in f['parameters']] + [f'{d}.{s}' for s, n in f['sites'].items() if n[0] == 'let'] + [f'{d}.{s}.b{i}' for s, n in f['sites'].items() if n[0] == 'case_of' for i in range(len(n[3]))]
        for s, n in f['sites'].items():
            k = n[0]
            if k == 'literal': yield from ((d, s, [k, x]) for x in ('n0', 'n1', 'n4', 'n17', 'nil') if x != n[1])
            if k == 'local': yield from ((d, s, [k, x]) for x in binders if x != n[1])
            if k == 'prim': yield d, s, [k, n[1], n[2][::-1]]; yield from ((d, s, [k, o, n[2]]) for o in ('add', 'sub', 'compare') if o != n[1])
            if k == 'case_of' and n[2] == 'order': yield d, s, [k, n[1], n[2], [[n[3][0][0], n[4]]], n[3][0][1]]; yield from ((d, s, [k, n[1], n[2], [[t, n[3][0][1]]], n[4]]) for t in range(3) if t != n[3][0][0])
            if k == 'case_of' and n[2] == 'list': yield d, s, [k, n[1], n[2], [[1, n[3][0][1]], [0, n[3][1][1]]], None]
            if k == 'call': yield from ((d, s, [k, e, n[2]]) for e in D if e != n[1] and len(D[e]['parameters']) == len(n[2]))
            if k == 'call':
                for i, j in I.combinations(range(len(n[2])), 2): a = list(n[2]); a[i], a[j] = a[j], a[i]; yield d, s, [k, n[1], a]
            if k == 'get' : yield d, s, [k, n[2], n[1]]
            if k in ('call', 'get', 'case'):       # drop the operation, forward one of its operands
                for x in (n[2] if k == 'call' else n[1:3] if k == 'get' else [n[3]]): yield d, s, ['let', x, x]
rnd = random.Random(1); battery = []
for n in range(2, 18):
    for q in (.3, .5, .7):
        t = [[0] * n for _ in range(n)]
        for a, b in I.combinations(range(n), 2): t[a][b] = t[b][a] = int(rnd.random() < q)
        if n < 14 or q < .7: battery.append(tuple(map(tuple, t)))
for Q in [(0, 1, 2, 3), (13, 14, 15, 16), (0, 5, 11, 16), (2, 3, 9, 12)]:
    for miss in [None, *I.combinations(Q, 2)]:
        t = [[0] * 17 for _ in range(17)]
        for a, b in I.combinations(Q, 2):
            if (a, b) != miss: t[a][b] = t[b][a] = 1
        battery.append(tuple(map(tuple, t)))
truth = [int(not any(all(t[a][b] for a, b in I.combinations(Q, 2)) for Q in I.combinations(range(len(t)), 4))) for t in battery]
def go(doc, t):
    try: r = interp.run(doc, t, 60000); return r['result'], r['W'], r['C']
    except KeyError: return 'REFUSED', 0, 0
assert [go(R, t)[0] for t in battery] == truth; print('battery', len(battery), 'graphs, truths', collections.Counter(truth), '; the unchanged program agrees on all')
tot = collections.Counter(); silent = []; prices = [go(R, TR)[1:], go(R, TB)[1:]]
for d, s, n in mut():
    old = D[d]['sites'][s]; D[d]['sites'][s] = n; a, b = go(R, TR), go(R, TB)
    if 'REFUSED' in (a[0], b[0]): tot['name out of scope'] += 1
    elif (a[0], b[0]) == (1, 1):
        w = sum(go(R, t)[0] != x for t, x in zip(battery, truth)); samep = [a[1:], b[1:]] == prices; tot['silent, ' + ('same answers on the battery' if not w else 'WRONG on the battery') + (', same price' if samep else ', other price')] += 1; silent.append((w, d, s, old, n, samep))
    else: tot['noticed'] += 1
    D[d]['sites'][s] = old
print(sum(tot.values()), 'mutants', dict(tot))
for w, d, s, o, n, p in sorted(silent, key=lambda x: -x[0]): print(f"{w:3d} wrong {'same price ' if p else 'other price'} {d}.{s} {json.dumps(o)} -> {json.dumps(n)}")
