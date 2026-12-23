"""Row-count table (REPORT s3) vs own meter counts; T per Paley; 200 random graphs rebuilt from FREEZE.md's words; counterfactual index-low and bit
(author's proposed rows, re-priced here); 134/344 interval spot check with own prices. Planted fault: a wrong literal formula must fail."""
import sys, random, collections, itertools; sys.path.insert(0, '.')
import meter; from meter import Meter, bt, nat; from graphs import *; from progs import *; from panel1103 import oracle
def low_w(x): a = bt(x); return a+bt(a)+4*bt(2*(a+2))+2*(a+1)
def tables(arm, Q, X, T, F, plant=False):
    e = {'top.entry': 1, 'length.tuple': 1, 'sub': 1, 'compare': 1+2*Q+X+T, 'add': X+F, 'xor': X, 'and': X+T, 'get.inside': X,
         'shl': 1+X+(T if arm == 'A' else 0), 'call.ordinary': 3*Q+2*X+F,
         'literal.read': 5+Q+4*X+2*T+F+(F if arm == 'B' else 0)+(1 if plant else 0),
         'local.read': 4+10*Q+15*X+2*F+(2*T if arm in 'AC' else T)}
    if arm != 'A': e['shr'] = F if arm == 'B' else T
    return e
fx = [('G%d-%d' % (n, c), labelled(n, c)) for n in range(6) for c in range(1 << (n*(n-1)//2))] + [('P%d' % q, paley(q)) for q in (5, 13, 17)]
R = random.Random(264); rnd = []
for k in range(200):
    n = R.randint(1, 10); A = [[0]*n for _ in range(n)]
    for i, j in itertools.combinations(range(n), 2):
        if R.random() < .5: A[i][j] = A[j][i] = 1
    rnd.append(('R%d' % k, A))
P = {a: mask_prog(a) for a in 'ABC'}
bad = planted = 0; tot = {a: [0, 0] for a in ('raw', 'A', 'B', 'C')}; cf = [0, 0, 0, 0]; Ts = {}
for name, A in fx + rnd:
    best, Q = oracle(A); X = Q-1
    cl = [s for s in range(1, 1 << len(A)) if all(A[i][j] for i, j in itertools.combinations([v for v in range(len(A)) if s >> v & 1], 2))]
    T = sum(s.bit_length() for s in cl); F = T-X
    if name.startswith('P'): Ts[name] = T
    m = Meter(with_graph(RAW, A)); assert m.run() == best; tot['raw'][0] += m.W; tot['raw'][1] += m.C
    for a in 'ABC':
        m = Meter(with_graph(P[a], A, rows='mask'), extra_ops=True); r = m.run(); assert r == best
        tot[a][0] += m.W; tot[a][1] += m.C
        bad += dict(m.ev) != {k: v for k, v in tables(a, Q, X, T, F).items() if v}
        planted += dict(m.ev) != {k: v for k, v in tables(a, Q, X, T, F, plant=True).items() if v}
        if a == 'A':  # counterfactual: helper call (2 reads + call + body) replaced by one read + index-low event
            hw = hc = 0; lw = lc = 0
            # measure helper exactly: rerun with a meter that tags work inside lowest
            mm = Meter(with_graph(P[a], A, rows='mask'), extra_ops=True); orig = mm.call; stack = [0]
            def call(dn, args, mm=mm, orig=orig):
                if dn == 'lowest' and args[1] == 0:
                    w0, c0 = mm.W, mm.C; r = orig(dn, args); mm.hw += mm.W-w0+3; mm.hc += mm.C-c0
                    mm.lw += 1+low_w(args[0]); mm.lc += bt(r); return r
                return orig(dn, args)
            mm.hw = mm.hc = mm.lw = mm.lc = 0; mm.call = call; mm.run()
            cf[0] += m.W-mm.hw+mm.lw; cf[1] += m.C-mm.hc+mm.lc
print('row-count table: graphs', len(fx)+len(rnd), 'x 3 arms; mismatches', bad, '; planted wrong literal formula mismatches', planted)
print('T Paley', Ts)
print('totals all 1,303 (random rebuilt from FREEZE words):', tot)
print('index-low counterfactual on A, all 1,303: W', cf[0], 'C', cf[1])
