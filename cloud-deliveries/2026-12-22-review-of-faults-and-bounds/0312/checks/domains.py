"""domains.py DELIVERY REF FIRST LAST [plant]: the same program over a finite domain with unions of kinds, tags, arities and widths, ALL members run.
Every member runs on the own model; the members at the four extreme work and construction prices and four random ones also on the evaluator.
The delivered certificate is made and checked for the isolated entry body. plant 'loose' lowers the upper work end by one; 'none' removes none from the claimed results."""
import sys, collections, random, time
import own, gen, native, author
from shapes import pick, members, offer
DEL, REF, a, z = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); plant = sys.argv[5:] and sys.argv[5]
B, C, K = author.load(DEL); N = collections.Counter(); bad = []; t0 = time.time(); gaps = []
def theirs(D): return B.dom(*(s if s[0] == 'n' else ('t', tuple(map(theirs, s[1]))) if s[0] == 't' else ('c', s[1], s[2], theirs(s[3])) for s in D))
for i in range(a, z):
    doc, fam = gen.make(i); r = random.Random(7*i+1)
    D = pick(i, fam, r)
    if D is None: N['no domain found'] += 1; continue
    N['programs'] += 1; N['programs '+fam] += 1; e = doc['program']['entry']; args = (theirs(D),)
    try: c = C.certify(doc, e, args)
    except B.Unknown as x: N['UNKNOWN '+str(x)] += 1; continue
    if not K.check(doc, c, e, args): bad.append((i, 'delivered checker refuses its own certificate')); continue
    R, S, X = c['bounds']['body']; R = author.conv(R); N['bounded programs'] += 1
    if plant == 'loose' and S: S = (S[0], (S[1][0]-1,)+S[1][1:])
    if plant == 'none': R -= own.DN
    T = author.table(c)
    if not own.verify(doc, T, e, (D,)): bad.append((i, 'own checker refuses the delivered table'))
    M = own.make(doc, e, (D,))[1]; N['own row tighter than delivered'] += M[1:] != (S, X); N['own results equal'] += M[0] == R
    pts = []
    for v in sorted(members(D), key=repr):
        s = own.Run(doc)
        try: x = s.call(e, [v]); st = 'return'
        except own.Unmatched: x = None; st = 'unmatched'
        p = tuple(s.p); pts.append((st, p, v)); N['members'] += 1; N['members '+st] += 1; b = S if st == 'return' else X
        if b is None or not author.inside(p, b): bad.append((i, 'OUTSIDE', v, st, p, b))
        if x is not None and not own.member(x, R): bad.append((i, 'RESULT not covered', v, x))
        b = M[1] if st == 'return' else M[2]
        if b is None or not author.inside(p, b) or x is not None and not own.member(x, M[0]): bad.append((i, 'own kernel broken', v, p, b))
    for st, b in (('return', S), ('unmatched', X)):
        P = [p for s, p, _ in pts if s == st]
        if b is None: continue
        if not P: N[st+' claimed possible, never happens'] += 1; continue
        N[st+' intervals'] += 1; lo = [min(q) for q in zip(*P)]; hi = [max(q) for q in zip(*P)]
        for j, y in enumerate('WCN'):
            N['%s %s lower end reached' % (st, y)] += lo[j] == b[0][j]; N['%s %s upper end reached' % (st, y)] += hi[j] == b[1][j]
        N[st+' wide W intervals'] += b[0][0] < b[1][0]; N[st+' wide W, both ends reached'] += b[0][0] < b[1][0] and lo[0] == b[0][0] and hi[0] == b[1][0]
        gaps.append((round(b[1][0]/hi[0], 3), i, st, b[1][0], hi[0]))
    few = {min(pts, key=lambda q: q[1])[2], max(pts, key=lambda q: q[1])[2], min(pts, key=lambda q: q[1][1])[2], max(pts, key=lambda q: q[1][1])[2]} | {q[2] for q in r.sample(pts, min(4, len(pts)))}
    for k, v in enumerate(sorted(few, key=repr)):
        n = native.native(REF, offer(doc, v, 'v%d' % k)); q = next(q for q in pts if q[2] == v); N['evaluator runs'] += 1
        if n[0] != q[0] or n[1] != (q[1][0]+1, q[1][1], q[1][2]+1): bad.append((i, 'evaluator differs from own model', v, n, q[:2]))
for k in sorted(N): print('%7d  %s' % (N[k], k))
print('largest upper/true maximum of W', sorted(gaps)[-3:]); print('FAULTS', len(bad)); [print('  ', str(x)[:400]) for x in bad[:8]]
print('seconds', round(time.time()-t0), file=sys.stderr)
