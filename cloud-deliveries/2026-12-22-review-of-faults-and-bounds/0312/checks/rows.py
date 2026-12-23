"""rows.py DELIVERY [plant]: each delivered primitive row on ALL boxes of natural intervals with ends below 18, and get/length/wrong kinds, against brute force
over every pair. Soundness and which ends are not tight. plant 'diagonal' removes the equal-width term from the delivered upper end of compare."""
import sys, collections, own, author
B, C, K = author.load(sys.argv[1]); plant = sys.argv[2:] == ['diagonal']; N = collections.Counter(); bad = []; ex = {}; M = 18
iv = [(a, b) for a in range(M) for b in range(a, M)]; bb = [own.bits(i) for i in range(2*M)]
val = {op: [[None]*M for _ in range(M)] for op in ('add', 'sub', 'compare')}
for op in val:
    for x in range(M):
        for y in range(M):
            r = x+y if op == 'add' else max(0, x-y); val[op][x][y] = (own.tariff(op, bb[x], bb[y]), 2 if op == 'compare' else bb[r], (x > y)+(x >= y) if op == 'compare' else r)
def box(op):                                  # brute minima and maxima over all boxes, by growing the box one row or column at a time
    f = lambda p, q: (min(p[0], q[0]), max(p[1], q[1]), min(p[2], q[2]), max(p[3], q[3]), min(p[4], q[4]), max(p[5], q[5]), p[6] | q[6])
    one = lambda t: (t[0], t[0], t[1], t[1], t[2], t[2], 1 << t[2])
    row = {}
    for y in range(M):
        for a in range(M):
            for b in range(a, M): t = one(val[op][b][y]); row[y, a, b] = t if a == b else f(row[y, a, b-1], t)
    for a, b in iv:
        for c in range(M):
            t = None
            for d in range(c, M): t = row[d, a, b] if t is None else f(t, row[d, a, b]); yield (a, b), (c, d), t
for op in ('add', 'sub', 'compare'):
    for p, q, t in box(op):
        R, S, X = B.prim(op, (('n',)+p,), (('n',)+q,)); (w0, c0, n0), (w1, c1, n1) = S; N[op+' boxes'] += 1
        if plant and op == 'compare' and max(own.bits(p[0]), own.bits(q[0])) <= min(own.bits(p[1]), own.bits(q[1])): w1 -= 2*max(own.bits(p[1]), own.bits(q[1]))
        res = {s[2] for s in R} if op == 'compare' else set(range(R[0][1], R[0][2]+1)); true = {i for i in range(2*M) if t[6] >> i & 1}
        if not (w0 <= t[0] and t[1] <= w1 and c0 <= t[2] and t[3] <= c1 and true <= res and X is None and n0 == n1 == 1): bad.append((op, p, q, S, t))
        N[op+' results exact'] += true == res
        for name, l in (('lower W', w0 == t[0]), ('upper W', w1 == t[1]), ('lower C', c0 == t[2]), ('upper C', c1 == t[3])):
            N[op+' '+name+' tight'] += l
            if not l: ex.setdefault((op, name), (p, q, 'delivered', S, 'true', t[:4]))
import random; bb8 = own.bits; r = random.Random(312)
for _ in range(20000):                       # wide naturals: own row (all width pairs) must lie within the delivered one
    p, q = (tuple(sorted(r.getrandbits(r.choice([1, 2, 5, 17, 33, 48])) for _ in 'ab')) for _ in 'xy'); op = r.choice(list(val))
    R, S, X = B.prim(op, (('n',)+p,), (('n',)+q,)); R2, S2 = own.arith(op, ('n',)+p, ('n',)+q); N['wide boxes'] += 1; N['wide boxes, own row tighter'] += S != S2
    if author.conv(R) != R2 or not (all(map(int.__le__, S[0], S2[0])) and all(map(int.__ge__, S[1], S2[1]))): bad.append((op, p, q, S, S2))
F = lambda *t: ('t', tuple((('n', i, i),) for i in range(3, 3+t[0])))
for j in range(6):
    for a, b in iv:
        R, S, X = B.getop((F(j),), (('n', a, b),)); g = [((2+bb[i], 0, 1), 3+i if i < j else None) for i in range(a, b+1)]; N['get boxes'] += 1
        if S != (min(x[0] for x in g), max(x[0] for x in g)) or {('n', x[1], x[1]) if x[1] is not None else B.NONE[0] for x in g} != set(R): bad.append(('get', j, a, b, R, S))
    if B.lengthop((F(j),)) != ((('n', j, j),), ((1+bb[j], bb[j], 1),)*2, None): bad.append(('length', j))
def edition(op, a, b):                       # E3-b's sets of possible construction widths
    m = max(a, b)
    if op == 'add': return {a+1} if a == b >= 2 else {m, m+1}
    return {1} if a < b else set(range(1, max(1, a-1)+1)) if a == b else set(range(1, a+1)) if a == b+1 else {a-1, a}
W = collections.defaultdict(set)
for x in range(256):
    for y in range(256): W['add', bb8(x), bb8(y)].add(bb8(x+y)); W['sub', bb8(x), bb8(y)].add(bb8(max(0, x-y)))
N['width pairs up to 8 with exactly the edition\'s result widths'] = sum(edition(*k) == v for k, v in W.items()); N['width pairs'] = len(W)
print(*('%7d  %s' % (N[k], k) for k in sorted(N)), sep='\n'); print(*ex.items(), sep='\n'); print('FAULTS', len(bad), bad[:2])
