"""check.py DELIVERY CORRECTED: no evaluator. Coverage of the generated programs, cut, trees, small sizes in full, price bounds."""
import sys, json, itertools, random, collections
sys.argv[3:] = ['', '0', '0']
import runs, lang, e3, witness, upper
from runs import Q, F, G, cert, jl
wd = lang.wd
def pats(kind, n, l):           # my own list of the forbidden patterns
    if kind == 'schur': return {(a, c - a, c) for c in range(2, n + 1) for a in range(1, c // 2 + 1)}
    return {tuple(range(a, z + 1, (z - a) // (l - 1))) for a in range(1, n + 1) for z in range(a + l - 1, n + 1) if (z - a) % (l - 1) == 0}
def read(g):
    """(asked length, fields compared with r, r, set of index tuples) as they stand in the program"""
    D = g['definitions']; T = D['patterns']['sites']; lit = lambda T, s: lang.constant(T[s][1])
    P = [tuple(lit(T, x) + 1 for x in k[2][1:]) for k in T.values() if k[0] == 'call' and k[1] == 'notmono']
    T = D['ranges']['sites']; R = [(lit(T, T[k[2][0]][2]), lit(T, k[2][1])) for k in T.values() if k[0] == 'prim' and k[1] == 'compare']
    T = D['check']['sites']; [n] = [lit(T, k[2][1]) for k in T.values() if k[0] == 'prim']
    return n, [i for i, _ in R], {r for _, r in R}, P
def cover():
    W, C = runs.whole(), runs.chunks(); lowers = [k for k in W if 'upper' not in k]; seen = 0
    par = {x[0]: (x[1], x[2], x[3], len(x[4])) for x in witness.DATA}; par['hand'] = par['S2']; par['last'] = par['W3']
    for k in lowers:
        kind, r, l, n = par[k.split('-')[0]]; m, I, R, P = read(W[k]()[0])
        assert (m, I, R) == (n, list(range(n)), {r}) and len(P) == len(set(P)) and set(P) == pats(kind, n, l), k; seen += 1
    print('flat programs whose length, ranges and patterns are exactly the right ones:', seen)
    st = {x['name']: x for x in json.loads((Q / 'STRUCTURE.json').read_text())}
    for nm in ('S5', 'W5'):
        kind, r, l, n = par[nm]; rep = st[nm]['rep']; got = []; vals = set()
        for k, (f, row) in C.items():
            if k[:2] == nm: g, v, d = f(); m, I, R, P = read(g); assert (m, I, R) == (max(rep), list(range(m)), {r}); got += [frozenset(p) for p in P]; vals.add(json.dumps(v))
        want = {frozenset(rep[i - 1] for i in p) for p in pats(kind, n, l)}
        print(nm, 'chunks: patterns', len(got), 'distinct', len(set(got)), 'needed', len(want), 'equal', set(got) == want, 'one input in all:', len(vals) == 1, '| without one chunk:', set(got[400:]) == want); assert set(got) == want and len(got) == len(want) and len(vals) == 1
    s = json.dumps
    a, b = s(G(upper.upper_graph('schur', 14, 3))), s(G(upper.upper_graph('schur', 13, 3))); print('the n=14 and the n=13 programs differ only in one literal:', a.replace('"n14"', '"n13"') == b, a.count('"n14"'))
def cut():
    c = json.loads((Q / 'UPPER-CUT.json').read_text()); f = [tuple(x['prefix']) for x in c['frontier']]; R = jl(Q / 'UPPER-CHUNKS.jsonl')
    ok = lambda f: all(p[0] == 0 for p in f) and len(set(f)) == len(f) and not any(p != q and q[:len(p)] == p for p in f for q in f) and sum(3 ** (14 - len(p)) for p in f) == 3 ** 13
    run = [tuple(p) for x in R for p in x['prefixes']]
    print('cut: prefix-free and of full measure 3^13:', ok(f), '| batches run are the cut:', run == f and all(x['status'] == 'MATCH' and x['result'].startswith('truth.1') for x in R), '| planted, one prefix dropped:', ok(f[:50] + f[51:])); assert ok(f) and run == f
    [print(k, 'sum over', len(X), 'runs W C E', *(sum(x[y] for x in X) for y in 'WCE')) for k, X in (('S3-upper', R), ('S5', [x for x in jl(Q / 'CHUNKS.jsonl') if x['key'][:2] == 'S5']), ('W5', [x for x in jl(Q / 'CHUNKS.jsonl') if x['key'][:2] == 'W5']))]
def tree(kind, n, r, t):
    """my tree checker, without recursion; returns (nodes, leaves, depth) or None"""
    st = [((0,), t)]; N = lf = dp = 0
    while st:
        p, x = st.pop(); N += 1; dp = max(dp, len(p))
        if type(x) is not list or len(x) != 3 or type(x[0]) is not list or any(type(c) is not int for c in x[0]) or tuple(x[0]) != p: return None
        if type(x[1]) is not int or x[1] not in (0, 1) or type(x[2]) is not list: return None
        if x[1]:
            if len(p) >= n or len(x[2]) != r: return None
            st += [(p + (c,), y) for c, y in enumerate(x[2])]; continue
        lf += 1
        if len(x[2]) != 3 or any(type(i) is not int or not 0 < i <= len(p) for i in x[2]): return None
        a, b, c = x[2]
        if not (a + b == c if kind == 'schur' else 0 < b - a == c - b) or len({p[a - 1], p[b - 1], p[c - 1]}) > 1: return None
    return N, lf, dp
def trees(rnd):
    for nm, kind, n, r in (('S3-upper', 'schur', 14, 3), ('W3-upper', 'vdw', 9, 2)):
        t = json.loads((Q / (nm + '.tree.json')).read_text()); print(nm, 'nodes, leaves, depth:', tree(kind, n, r, t)); g = G(upper.upper_graph(kind, n, r)); cnt = collections.Counter()
        for _ in range(150 if n == 14 else 400):          # one or two random changes anywhere; program against my checker
            x = json.loads(json.dumps(t))
            for _ in range(rnd.choice((1, 1, 2))):
                y = x; z = None
                while type(y) is list and y and (z is None or rnd.random() < .93): z = y; i = rnd.choice((0, 1, 2, 2, 2, 2, 2)) if len(y) == 3 and type(y[0]) is list else rnd.randrange(len(y)); y = y[i]
                k = rnd.randrange(5)
                if k < 2 and type(y) is int: z[i] = max(0, y + rnd.choice((-1, 1, 2)))
                elif k == 2: z.pop(i)
                elif k == 3: z.insert(i, json.loads(json.dumps(rnd.choice(z))))
                else: z[i] = rnd.choice((0, 1, 2, [], [1, 1, 2], [1, 2, 3], 'NONE'))
            a, b = lang.run(g, x)[0] == 'truth.1', tree(kind, n, r, x) is not None; cnt[a, b] += 1; assert a == b
        print('  changed trees, (program accepts, my checker accepts):', dict(cnt))
def small():
    tot = 0; K = collections.Counter()
    for kind, n, r, l in [('schur', n, r, 3) for n in range(1, 6) for r in (1, 2)] + [('schur', 4, 3, 3), ('vdw', 5, 2, 3), ('vdw', 6, 1, 3), ('vdw', 4, 2, 4), ('vdw', 5, 1, 5)]:
        g = G(e3.lower_graph(kind, n, r, l))
        for k in range(n + 2):
            for v in itertools.product([*range(r + 1), 'NONE'] + ([[], [0]] if n < 5 else []), repeat=k):
                c = cert(kind, n, r, l, list(v)); K[c] += 1; assert lang.run(g, list(v))[0] == 'color_result.%d' % c
    print('all tuples of small sizes, answers by kind:', dict(K))
def bounds(rnd):
    Qw = lambda t: 4 * t + 4 + 4 * wd(4 * t + 4); worst = {}; cnt = 0; over = []
    def one(kind, n, r, l, v, g, why):
        nonlocal cnt
        a, W, C, E = lang.run(g, v); M = len(pats(kind, n, l)); B, K = wd(n), wd(r); cnt += 1
        w = 12 + B + Qw(B) + n * (8 + B + Qw(K)) + M * (l + 3 + (l - 1) * (10 + 2 * B + Qw(K))); c = B + 2 + 2 * n + 2 * (l - 1) * M
        if W > w or C > c: over.append((kind, n, r, l, v, a, W, w, C, c))
        worst[why] = max(worst.get(why, 0), W / w)
    for kind, l in (('schur', 3), ('vdw', 3), ('vdw', 4), ('vdw', 5)):
        for n in range(1, 8):
            for r in (1, 2, 3):
                g = G(e3.lower_graph(kind, n, r, l))
                if r ** n <= 300: [one(kind, n, r, l, list(v), g, 'all colourings, n<8') for v in itertools.product(range(r), repeat=n)]
        for n in (9, 16, 17, 31, 32, 33, 63, 64, 65, 90):
            for r in (2, 3, 7, 8, 40):
                g = G(e3.lower_graph(kind, n, r, l)); [one(kind, n, r, l, [rnd.randrange(r) for _ in range(n)], g, 'random') for _ in range(2)]
                one(kind, n, r, l, [min(r - 1, i) for i in range(n)], g, 'random')
    print('price bound of PROOFS.md:22-23, inputs tried', cnt, 'above the bound', len(over), over[:3], 'largest W/bound', {k: round(x, 3) for k, x in worst.items()})
    # PROOFS.md:24: comparisons of prefixeq for a parent of depth m
    g = G(upper.upper_graph('schur', 14, 3)); g['entry'] = 'w'; g['definitions']['w'] = json.loads(json.dumps(e3.defn('w', ['t'], e3.call('prefixeq', e3.loc('t'), e3.loc('t'), e3.const(0), e3.length(e3.loc('t'))))))
    print('prefixeq, parent depth m: compares made:', [(m, (lang.run(g, [0] * m)[2] - wd(m) - sum(wd(i) for i in range(1, m + 1))) // 2) for m in (1, 2, 5, 13)])
    # upper price for paths: all trees of the maker for r=1,2 and larger n
    for kind, n, r in (('schur', 2, 1), ('schur', 5, 2), ('schur', 40, 2), ('vdw', 9, 2), ('schur', 14, 3), ('schur', 1000, 3)):
        t = upper.create(kind, n if n < 20 else {2: 5, 3: 14}[r], r, [0]); N = tree(kind, n, r, t)[0]; a, W, C, E = lang.run(G(upper.upper_graph(kind, n, r)) if n < 1000 else g0(kind, n, r), t)
        print('upper', kind, n, r, 'T', N, 'W', W, 'W/(T n (B+K+bits(B+K)))', round(W / (N * n * (wd(n) + wd(r) + wd(wd(n) + wd(r)))), 2), 'C/(T n B)', round(C / (N * n * wd(n)), 3)); assert a == 'truth.1'
def g0(kind, n, r): return G(upper.upper_graph(kind, n, r))
if __name__ == '__main__':
    rnd = random.Random(419); cover(); cut(); trees(rnd); small(); bounds(rnd)
    n = {c['key']: c for c in json.loads((Q / 'CERTIFICATES.json').read_text())}
    for nm in ('S1', 'S2', 'S3', 'S4', 'S5', 'W3', 'W4', 'W5'): c = n[nm + '-valid']; assert cert(c['kind'], c['n'], c['r'], c['l'], c['values']) == 0
    assert all(cert(c['kind'], c['n'], c['r'], c['l'], c['values']) == c['expected'] for c in n.values()); print('my checker agrees on all', len(n), 'certificates')
    r = [x for x in jl(Q / 'LOWER-MODEL.jsonl') if x['witnesses'] == [[2, 2, 4]]]; print('controls with (2,2,4) as the only pattern:', [x['key'] for x in r])
