"""campaign.py DELIVERY REF FIRST LAST [plant]: own random starts, native, against the delivered bounds and the own kernel.
Each start: an ample grant, two short grants, one scheduled stop. plant: 'upper' lowers the delivered upper work end by one, 'model' drops one unit in the own add tariff."""
import sys, collections, random, json, time
import own, gen, native, author
DEL, REF, a, z = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); plant = sys.argv[5:] and sys.argv[5]
B, C, K = author.load(DEL); N = collections.Counter(); bad = []; t0 = time.time(); worst = (1, -1)
if plant == 'model': t = own.tariff; own.tariff = lambda op, x, y: t(op, x, y)-(op == 'add')
for i in range(a, z):
    doc, fam = gen.make(i); n0 = native.native(REF, doc)
    if n0[0].startswith('exit'): N['refused by the evaluator: '+n0[2][:70]] += 1; continue
    m = own.run(doc); r = random.Random(i); W, G, E = n0[1]; vis = m[3]
    runs = [('ample', doc, n0)]
    for kind in ('short W', 'short C', 'stop'):
        d = json.loads(json.dumps(doc)); d['start'] += '-'+kind[-1]
        if kind == 'short W': d['grant'] = {'W': r.randrange(W+1), 'C': G+r.randrange(3)}
        if kind == 'short C': d['grant'] = {'W': W+r.randrange(3), 'C': r.randrange(G+1)}
        if kind == 'stop': (dd, o), v = r.choice(sorted(vis.items())); d['context']['schedule'] = {'selection': [dd, o, r.randrange(1, v+1)], 'after': r.choice(['before-quote', 'hold', 'commit']), 'cause': 'c'}
        runs.append((kind, d, native.native(REF, d)))
    shape = doc['pool'][doc['admissions']['h0']]; N['input '+('natural' if type(shape) is int else shape[0])] += 1
    for kind, d, n in runs:
        N['starts'] += 1; N['family '+fam] += 1; N['status '+n[0]] += 1
        q = own.run(d)[:3]
        if q != n: bad.append((i, kind, 'own model differs', q, n))
        try: c = C.certify(d)
        except B.Unknown as x: N['UNKNOWN '+str(x)] += 1; continue
        except RecursionError: N['RecursionError from certify'] += 1; continue
        if not K.check(d, c): bad.append((i, kind, 'delivered checker refuses the delivered certificate')); continue
        b = c['bounds']; up = b['prefix'][1]
        if plant == 'upper': up = (up[0]-1,)+up[1:]
        N['bounded'] += 1; N['funded'] += b['funded']
        if not author.inside(n[1], (b['prefix'][0], up)): bad.append((i, kind, 'OUTSIDE', n, b['prefix']))
        if n[0] == 'return':
            lo, hi = b['result_width']
            if not lo <= n[2] <= hi: bad.append((i, kind, 'WIDTH', n, b['result_width']))
            N['width exact'] += lo == hi == n[2]; N['returns'] += 1
        if n[0] == 'return' and b['return'] is None or n[0] == 'unmatched' and b['failure'] is None: bad.append((i, kind, 'outcome said impossible'))
        if kind == 'ample':
            N['ample exact W,C,N'] += b['prefix'][0] == b['prefix'][1]; N['ample upper W reached'] += up[0] == n[1][0]; N['ample lower W reached'] += b['prefix'][0][0] == n[1][0]
            worst = max(worst, (round(up[0]/n[1][0], 3), i))
            if fam in ('recur', 'mutual'): N['rows of the longest recursive table'] = max(N['rows of the longest recursive table'], len(c['table']))
        # the same certificate against the own checker, and own bounds against the delivered ones
        T = author.table(c); D, A = d['program']['entry'], own.start_domain(d)
        if T is None or not own.verify(d, T, D, A): bad.append((i, kind, 'own checker refuses the delivered table')); continue
        N['own checker accepts'] += 1
        (lo, hi), w = own.bound(d, own.make(d)[1])
        if not (all(map(int.__ge__, lo, b['prefix'][0])) and all(map(int.__le__, hi, b['prefix'][1])) and w == b['result_width']) or not author.inside(n[1], (lo, hi)): bad.append((i, kind, 'own bound not within the delivered one', (lo, hi), b['prefix']))
        N['own bound tighter'] += (lo, hi) != b['prefix']
for k in sorted(N): print('%7d  %s' % (N[k], k))
print('largest upper/actual W on an ample grant', worst); print('FAULTS', len(bad)); [print('  ', x) for x in bad[:8]]
print('seconds', round(time.time()-t0), file=sys.stderr)
