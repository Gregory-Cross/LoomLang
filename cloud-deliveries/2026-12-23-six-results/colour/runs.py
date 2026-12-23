"""runs.py DELIVERY CORRECTED EVALUATOR SEED K [big]: K runs drawn from the 58 whole runs of the corrected table, plus K/2 of the
chunk runs, on the given evaluator. Each start is built twice: with the delivery's generator (byte-equal start and record?) and
with my own names, pool and key (same answer and price?). Then wrong and right certificates of my own. big: the three long runs."""
import sys, os, json, hashlib, random, subprocess, time
sys.path.insert(1, sys.argv[1]); sys.path.insert(2, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import e3, witness, upper, ev, lang
from pathlib import Path
Q, F, IMG = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; seed, K = int(sys.argv[4]), int(sys.argv[5])
sha = lambda b: hashlib.sha256(b).hexdigest(); jl = lambda p: [json.loads(x) for x in p.read_text().splitlines()]
G = lambda g: json.loads(json.dumps(g))
def own(prog, value, W=50_000_000, C=10_000_000):
    """my start: the program's constants under the program's names, the value in a separate part of the pool"""
    pool = {'empty': ['tuple', []], 'none': ['case', 'option', 2, 0, 'empty']}; ids = {('t',): 'empty'}
    def names(x):
        if type(x) is list:
            if len(x) == 2 and x[0] == 'literal' and type(x[1]) is str: yield x[1]
            for y in x: yield from names(y)
        elif type(x) is dict:
            for y in x.values(): yield from names(y)
    for k in sorted(set(names(prog))):
        v = lang.constant(k); pool[k] = v if type(v) is int else ['case', v.ch, {'truth': 2}.get(v.ch, 4), v.tag, 'empty']
        if type(v) is int: ids[v] = k
    def put(v):
        if v in ('NONE',): return 'none'
        if v == 'TRUE': pool.setdefault('yes', ['case', 'truth', 2, 1, 'empty']); return 'yes'
        k = v if type(v) is int else ('t', *map(put, v))
        if k not in ids: ids[k] = 'v%d' % len(pool); pool[ids[k]] = v if type(v) is int else ['tuple', list(k[1:])]
        return ids[k]
    a = put(value)
    return {'batch': 'colour', 'start': sha(json.dumps([prog, value]).encode()), 'context': {'admission': 'ad', 'admission_map': 'am', 'build': 'b', 'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': 'a3b-pair'}, 'export': 'b', 'program': 'pr', 'schedule': 'no-external-interruption', 'scope': 'serial-root'},
            'pool': pool, 'admissions': {'cert': a}, 'offered': ['cert'], 'grant': {'W': W, 'C': C}, 'declarations': [['color_result', 4], ['ord4', 4]], 'program': prog, 'selection': ['check', 'entry', 1], 'builtin_pool': ['empty', 'none']}
def stream(doc, raw=None, limit=600):
    """exit, answer, W, C, paid events, record bytes, record digest; the record is not kept"""
    raw = raw or ev.enc(doc); h = hashlib.sha256(); n = E = 0; old = b''
    with open(os.environ.get('TMP_IN', '/dev/shm/colour%d' % os.getpid()), 'w+b') as f:
        f.write(raw); f.seek(0)
        p = subprocess.Popen([IMG, doc['batch'] + '/' + doc['start'], 'ordinary', 'program-stdin', str(len(raw))], stdin=f, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        for l in p.stdout:
            h.update(l); n += len(l)
            if b'"kind":"private-event"' in l: E += 1; old = l
            last = l
        err = p.stderr.read(); rc = p.wait(); os.unlink(f.name)
    if rc or err: return {'exit': rc, 'err': err[:150].decode()}
    e = json.loads(old); q = json.loads(last)['projection']; assert e['committed_prefix_after'] == E
    return {'result': str(q.get('result', q)).replace('(⟨⟩)', ''), 'W': e['committed_pair'][0], 'C': e['committed_pair'][1], 'E': E, 'bytes': n, 'sha': h.hexdigest()}
def whole():
    """key -> (program, value, their start document) for the 58 whole runs"""
    R = {}
    for c in json.loads((Q / 'CERTIFICATES.json').read_text()) + [dict(key='hand-S2-near', kind='schur', n=4, r=2, l=3, values=[0, 0, 1, 0]), dict(key='last-W3', kind='vdw', n=8, r=2, l=3, values=[0, 0, 1, 1, 0, 0, 1, 0])]:
        def f(c=c):
            g = e3.lower_graph(c['kind'], c['n'], c['r'], c['l']); return G(g), c['values'], e3.make_start(g, c['values'], max(c['n'], c['r'] + 2), c['key'])
        R[c['key']] = f
    for nm, kind, n, r in [('S3-upper', 'schur', 14, 3), ('W3-upper', 'vdw', 9, 2)]:
        for fault in ('', '-missing_child', '-prefix', '-bad_leaf'):
            def f(nm=nm, kind=kind, n=n, r=r, fault=fault):
                x = json.loads((Q / (nm + '.tree.json')).read_text()); g = json.loads((Q / (nm + '.program.json')).read_text()); assert g == G(upper.upper_graph(kind, n, r))
                if fault == '-missing_child': x[2].pop()
                if fault == '-prefix': x[2][0][0][-1] = (x[2][0][0][-1] + 1) % r
                if fault == '-bad_leaf':
                    y = x
                    while y[1]: y = y[2][0]
                    y[2] = [0, 0, 0]
                return g, x, e3.make_start(g, x, max(n, r + 2), nm + fault, W=50_000_000, C=10_000_000)
            R[nm + fault] = f
    return R
def batch(prefixes, n=14, r=3):
    g = upper.upper_graph('schur', n, r); L, c = e3.loc, e3.const; tests = []
    for j, p in enumerate(prefixes):
        same = e3.all_of([e3.guard_eq(e3.get(L('p'), c(i)), c(x)) for i, x in enumerate(p)])
        tests.append(e3.bind('node', e3.get(L('t'), c(j)), e3.bind('p', e3.get(L('node'), c(0)), e3.guard_eq(e3.length(L('p')), c(len(p)), e3.cond(same, e3.call('verify', L('node')), e3.F)))))
    g['definitions']['check'] = e3.defn('check', ['t'], e3.guard_eq(e3.length(L('t')), c(len(prefixes)), e3.all_of(tests))); return g
def node(t, p):
    for c in p[1:]: t = t[2][c]
    assert t[0] == p; return t
def chunks():
    R = {}; st = {x['name']: x for x in json.loads((Q / 'STRUCTURE.json').read_text())}
    for row in jl(Q / 'CHUNKS.jsonl'):
        def f(row=row):
            nm = row['key'][:2]; kind, r, l, v = next(x[1:] for x in witness.DATA if x[0] == nm); s = st[nm]
            g = e3.lower_graph(kind, len(v), r, l, s.get('rep'), row['segment']); val = s.get('compressed', v)
            assert [val[i - 1] for i in s['rep']] == v if 'rep' in s else True
            return G(g), val, e3.make_start(g, val, max(len(v), r + 2), row['key'])
        R[row['key']] = (f, row)
    t = json.loads((Q / 'S3-upper.tree.json').read_text())
    for row in jl(Q / 'UPPER-CHUNKS.jsonl'):
        def f(row=row):
            v = [node(t, p) for p in row['prefixes']]; g = batch(row['prefixes']); assert sha(e3.raw(g)) == row['program_sha256']
            return G(g), v, e3.make_start(g, v, max(14, len(v)), row['key'], W=50_000_000, C=10_000_000)
        R[row['key']] = (f, row)
    return R
def compare(key, f, want, record):
    g, v, d = f(); raw = e3.raw(d); a = stream(d, raw); b = stream(own(g, v)); m = lang.run(g, v)
    assert sha(raw) == want.get('doc_sha256', want.get('start_sha256')), 'start bytes'
    w = (want['result'].replace('(⟨⟩)', ''), want['W'], want['C'], want['E'])
    same = [(x['result'], x['W'], x['C'], x['E']) == w for x in (a, b)] + [m == w]
    print(key, *w, '| their start, my start, my interpreter agree:', *same, '| record digest equal' if a['sha'] == want['record_sha256'] else '| record differs (%d, theirs %d bytes)' % (a['bytes'], want['record_bytes']), flush=True)
    assert all(same) and (a['sha'] == want['record_sha256'] or not record)
def cert(kind, n, r, l, v):     # my checker for lower certificates; same codes as the program
    if type(v) is not list or len(v) != n: return 1
    if any(type(x) is not int or not 0 <= x < r for x in v): return 2
    S = [{i + 1 for i in range(n) if v[i] == c} for c in range(r)]
    if kind == 'schur': return 3 if any(a + b in s for s in S for a in s for b in s) else 0
    return 3 if any(all(a + i * d in s for i in range(l)) for s in S for a in s for d in range(1, n)) else 0
def mine():
    S3 = witness.S3; n = 0; cls = [[i + 1 for i in range(13) if S3[i] == c] for c in range(3)]
    low = [('S3 colours renamed', 13, [(x + 1) % 3 for x in S3]), ('S3 backwards', 13, S3[::-1]), ('S3, 7 in colour 0', 13, S3[:6] + [0] + S3[7:]), ('S3, 7 in colour 1', 13, S3[:6] + [1] + S3[7:]),
           ('colours 1..3', 13, [x + 1 for x in S3]), ('classes', 13, cls), ('wrapped', 13, [S3]), ('first field is (0)', 13, [[0]] + S3[1:]), ('last field huge', 13, S3[:12] + [2**70]), ('all fields ()', 13, [[]] * 13),
           ('weak Schur, 1 1 2 alike', 13, [0, 0, 1, 0, 1, 1, 1, 0, 2, 2, 2, 2, 2]), ('12 of 13', 13, S3[:12]), ('S3 and 0 at n=14', 14, S3 + [0]), ('S3 and 1 at n=14', 14, S3 + [1]), ('S3 and 2 at n=14', 14, S3 + [2]), ('S3 at n=14', 14, S3)]
    for nm, k, v in low:
        g = G(e3.lower_graph('schur', k, 3, 3)); a = stream(own(g, v)); w = cert('schur', k, 3, 3, v); assert a['result'] == 'color_result.%d' % w == lang.run(g, v)[0], (nm, a, w); print('lower |', nm, '|', a['result']); n += 1
    t = json.loads((Q / 'S3-upper.tree.json').read_text()); w3 = json.loads((Q / 'W3-upper.tree.json').read_text()); s2 = upper.create('schur', 5, 2, [0]); f = lambda x: x if x[1] == 0 else f(x[2][0])
    cp = lambda x: json.loads(json.dumps(x)); ren = lambda x: [[1 - c for c in x[0]], x[1], x[2] if x[1] == 0 else [ren(y) for y in x[2]]]
    def rev(x): return [x[0], x[1], x[2][::-1] if x[1] == 0 else [rev(y) for y in x[2]]]
    def swp(x): return [x[0], x[1], [x[2][1], x[2][0], x[2][2]] if x[1] == 0 else [swp(y) for y in x[2]]]
    up = [('S2 tree, n=5', 'schur', 5, 2, s2, 1), ('S2 tree, n=6 (true, weaker)', 'schur', 6, 2, s2, 1), ('S2 tree, n=4 (false)', 'schur', 4, 2, s2, 0), ('S3 tree, n=13 (false)', 'schur', 13, 3, t, 0), ('W3 tree, n=8 (false)', 'vdw', 8, 2, w3, 0),
          ('S2 leaves b,a,c', 'schur', 5, 2, swp(s2), 1), ('S2 tree, colours swapped (RIGHT)', 'schur', 5, 2, ren(s2), 0), ('S2 leaves c,b,a (no sum in that order)', 'schur', 5, 2, rev(s2), 0), ('W3 leaves c,b,a (RIGHT, step < 0)', 'vdw', 9, 2, rev(w3), 0),
          ('root a leaf 1,1,1', 'schur', 5, 2, [[0], 0, [1, 1, 1]], 0), ('root a leaf 0,1,1', 'schur', 5, 2, [[0], 0, [0, 1, 1]], 0), ('no children', 'schur', 5, 2, [[0], 1, []], 0), ('first child twice', 'schur', 5, 2, [s2[0], 1, [s2[2][0], s2[2][0]]], 0),
          ('children swapped', 'schur', 5, 2, [s2[0], 1, s2[2][::-1]], 0), ('three children', 'schur', 5, 2, [s2[0], 1, s2[2] + [s2[2][1]]], 0), ('flag 2', 'schur', 5, 2, [s2[0], 2, s2[2]], 0), ('flag (1)', 'schur', 5, 2, [s2[0], [1], s2[2]], 0), ('a number', 'schur', 5, 2, 0, 0), ('()', 'schur', 5, 2, [], 0), ('empty prefix', 'schur', 5, 2, [[], 1, s2[2]], 0),
          ('subtree of 0,1 as the root', 'schur', 5, 2, s2[2][1], 0), ('4 fields', 'schur', 5, 2, s2 + [0], 0)]
    for nm, kind, k, r, v, w in up:
        g = G(upper.upper_graph(kind, k, r)); a = stream(own(g, v)); assert a.get('result') == 'truth.%d' % w == lang.run(g, v)[0], (nm, a, w); print('upper |', nm, '|', a['result']); n += 1
    b = [s2[2][0], s2[2][1]]; P = [x[0] for x in b]
    for nm, v, w in [('batch of both subtrees', b, 1), ('batch, one short', b[:1], 0), ('batch, one twice', [b[0], b[0]], 0), ('batch, other order', b[::-1], 0), ('batch, one more', b + b[:1], 0)]:
        a = stream(own(G(batch(P, 5, 2)), v)); assert a['result'] == 'truth.%d' % w, nm; print('upper |', nm, '|', a['result']); n += 1
    print('own certificates run:', n)
if __name__ == '__main__':
    W, C = whole(), chunks(); T = {x['key'][5:]: x for x in jl(F / 'RUNS.jsonl')}; big = ['S3-upper', 'S5-valid', 'W5-valid']
    assert set(W) == set(T) and len(C) == 75
    if 'big' in sys.argv:
        for k in big:
            g, v, d = W[k](); raw = e3.raw(d); t = time.time(); a = stream(d, raw); w = T[k]
            print(k, a, '| all equal:', sha(raw) == w['doc_sha256'] and (a['result'] + '(⟨⟩)', a['W'], a['C'], a['E'], a['bytes'], a['sha']) == (w['result'], w['W'], w['C'], w['E'], w['record_bytes'], w['record_sha256']), round(time.time() - t), 's', flush=True)
        sys.exit()
    rnd = random.Random(seed); print('seed', seed)
    for k in sorted(rnd.sample([k for k in W if k not in big], K)): compare(k, W[k], T[k], True)
    for k in rnd.sample(list(C), K // 2): compare(k, C[k][0], C[k][1], False)
    try: compare('S2-valid', W['S2-valid'], {**T['S2-valid'], 'W': 423}, True); print('PLANTED FAULT NOT SEEN')
    except AssertionError: print('planted fault (W+1) is seen')
    mine()
