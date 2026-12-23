"""runs.py DELIVERY EVALUATOR [fault]: their rows again. (1) the 18 PROGRAMS as delivered, (2) the 24 finished rows of native.jsonl with input
digest, record digest, answer, W, C, events, (3) every row of prices.csv, examples.csv, plain.csv in my reader, (4) a seeded draw of rows on the evaluator.
fault: price one compare row by one more; every table must then fail."""
import sys, csv, json, random, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from m import *
D, EV = sys.argv[1:3]; SEED = 20261223427
def linked(xs):
    r = ()
    for x in reversed(xs): r = (x, r)
    return r
def main():
    P = {f[:-5]: load(D, f[:-5]) for f in sorted(os.listdir(D + '/PROGRAMS'))}
    if 'fault' in sys.argv: O_ = P['heap_push']; j = [s for s in O_.defs['heap_meld']['sites'].items() if s[1][0] == 'literal'][0]; j[1][1] = 'one'; P['heap_push'] = Prog(O_.doc)
    ok = 0
    for n, p in P.items():
        raw = open(D + '/PROGRAMS/%s.json' % n, 'rb').read(); a = p.lit(p.doc['admissions']['input']); v, c = p.run(*a); r = native(EV, raw, n); g = p.doc['grant']
        good = r[0] == 0 and r[1] == show(v) and r[2] == c == (g['W'], g['C'], c[2]); ok += good
        if not good: print('PROGRAM', n, c, g, r)
    print('programs as delivered: %d of %d: answer, W, C, events, and grant = price' % (ok, len(P)))
    rows = {}
    for r in csv.reader(open(D + '/prices.csv')):
        if r[0] != 'n': rows.setdefault((int(r[0]), r[1]), []).append(tuple(map(int, r[2:])))
    q, h, m, s = ((), ()), (), (), (); bad = tot = 0; pick = []; kept = {}; ev = 0
    rng = random.Random(SEED); draw = set(rng.sample(range(1, 1001), 14)); small = (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1000)
    def one(n, op, *a):
        nonlocal bad, tot, ev
        v, c = P[op].run(*a); want = rows[n, op].pop(0); tot += 1; ev += c[2]
        if c != want:
            bad += 1
            if bad < 4: print('ROW', n, op, c, want)
        if n in draw or op.endswith('_ok') and n <= 256: pick.append((n, op, a, want))
        return v
    for n in range(1, 1001):
        q = one(n, 'queue_push', q, n); one(n, 'queue_pop', q); h = one(n, 'heap_push', h, n); one(n, 'heap_min', h); one(n, 'heap_pop', h)
        m = one(n, 'map_insert', m, n, n); one(n, 'map_get', m, n); s = one(n, 'set_add', s, n); one(n, 'set_has', s, n); one(n, 'queue_pop', ((0, ()), linked(range(n))))
        if n in small:
            for o, x in ('queue_ok', q), ('heap_ok', h), ('map_ok', m), ('set_ok', s): assert one(n, o, x) == 1
            kept[n] = q, h, m, s
    print('prices.csv in my reader: %d rows, %d differ, %d events, left over %d' % (tot, bad, ev, sum(map(len, rows.values()))))
    t2 = []
    for r in csv.DictReader(open(D + '/examples.csv')):
        n = int(r['n']); w = tuple(int(r[k]) for k in 'WCE'); a = (n,) if r['example'] == 'chain' else (linked([i % 8 if r['example'] == 'mod8' else i for i in range(n)]), ())
        t2.append((n, 'chain_shortest' if r['example'] == 'chain' else 'count_list', a, w))
    e3 = len(t2)
    for r in csv.DictReader(open(D + '/plain.csv')):
        n = int(r['n']); f = r['family']; a = (n,) if f == 'chain' else (linked([i % 8 if f == 'mod8' else i for i in range(n)]), ())
        t2.append((n, 'direct_chain' if f == 'chain' else 'assoc_count', a, tuple(int(r['baseline' + k]) for k in 'WCE')))
        t2.append((n, 'chain_shortest' if f == 'chain' else 'count_list', a, tuple(int(r['proposed' + k]) for k in 'WCE')))
    b2 = sum(P[o].run(*a)[1] != w for n, o, a, w in t2); print('examples.csv %d rows, plain.csv %d rows (two prices each) in my reader: %d differ' % (e3, (len(t2) - e3) // 2, b2))
    pick = rng.sample(pick, 40) + rng.sample([x for x in t2 if x[3][2] < 30000], 12); good = 0; print('draw, seed', SEED, '(n op W C events | record bytes)')
    for i, (n, o, a, w) in enumerate(pick):
        v, c = P[o].run(*a); k = 'd%d' % i; r = native(EV, start(P[o].doc, a, w[0], w[1], k), k); g = r[0] == 0 and r[1] == show(v) and r[2] == w; good += g
        print(' ', n, o, *w, '|', r[4], '' if g else 'DIFFERS %s' % (r[:3],))
    print('drawn rows on the evaluator: %d of %d equal in answer, W, C, events' % (good, len(pick)))
    st = {1: None}; q, h, m, s = ((), ()), (), (), ()
    for n in 1, 2: kept[n] = kept[n]
    g = [0] * 5; tot = 0
    for l in open(D + '/native.jsonl'):
        r = json.loads(l); n, o = r['id'][1:].split('-'); n = int(n); q, h, m, s = kept[n]; tot += 1
        a = dict(queue_push=(q, n + 1), queue_pop=(q,), heap_push=(h, n + 1), heap_pop=(h,), heap_min=(h,), map_insert=(m, n + 1, n), map_get=(m, n), set_add=(s, n + 1), set_has=(s, n), queue_ok=(q,), heap_ok=(h,), map_ok=(m,), set_ok=(s,), count_list=(linked(range(n)), ()), chain_shortest=(n,))[o]
        raw = start(P[o].doc, a, *r['expected'][:2], r['id']); z = native(EV, raw, r['id'])
        for i, x in enumerate((hashlib.sha256(raw).hexdigest() == r['input_sha256'], z[3] == r['sha256'], z[1] == str(r['actual_result']), list(z[2]) == r['actual'], z[4] == r['bytes'])): g[i] += x
    print('native.jsonl, %d rows: same input digest %d, same record digest %d, answer %d, W/C/events %d, record length %d' % (tot, *g))
big(main)
