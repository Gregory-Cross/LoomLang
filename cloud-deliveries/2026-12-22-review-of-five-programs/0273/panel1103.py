"""Recompute the report's A, B, C and raw on the 1,103 exact fixtures + D + truth-raw (reviewer meter)."""
import sys, json, collections; sys.path.insert(0, '.')
from meter import Meter; from graphs import *; from progs import *
from itertools import combinations
def oracle(A):  # independent: clique count and largest by subset bitmask DP
    n = len(A); nb = [sum(A[i][j] << j for j in range(n)) for i in range(n)]
    cl = [True]*(1 << n); best = 0; Q = 0
    for s in range(1 << n):
        if s:
            v = (s & -s).bit_length()-1; r = s & (s-1); cl[s] = cl[r] and (nb[v] & r) == r
        if cl[s]: Q += 1; best = max(best, bin(s).count('1'))
    return best, Q
P = {a: mask_prog(a) for a in 'ABC'}; P['D'] = cursor_prog(); P['raw'] = RAW; P['truth'] = truth_raw()
def run(arm, A):
    if arm in ('raw', 'truth'): d = with_graph(P[arm], A, rows='truth' if arm == 'truth' else 'matrix')
    elif arm == 'D': d = with_graph(P[arm], [[0]*0 for _ in A], rows='mask'); d = with_graph(P[arm], [r for r in upper(A)], rows='mask')
    else: d = with_graph(P[arm], A, rows='mask')
    m = Meter(d, extra_ops=True); r = m.run(); return r, m
if __name__ == '__main__':
    fx = [('G%d-%d' % (n, c), labelled(n, c)) for n in range(6) for c in range(1 << (n*(n-1)//2))] + [('P%d' % q, paley(q)) for q in (5, 13, 17)]
    tot = {a: [0, 0, 0] for a in P}; wins = collections.Counter(); per = {}
    for name, A in fx:
        best, Q = oracle(A)
        row = {}
        for a in P:
            r, m = run(a, A); assert r == best, (name, a, r, best)
            tot[a][0] += m.W; tot[a][1] += m.C; tot[a][2] += m.paid; row[a] = (m.W, m.C, m.paid, m.ev.get('and', 0), m.ev.get('shl', 0), m.ev.get('shr', 0))
        for a in 'ABCD': wins[a] += row[a][0] < row['raw'][0]
        wins['truth'] += row['truth'][0] < row['raw'][0]
        if name.startswith('P'): per[name] = (best, Q, row)
    print('fixtures', len(fx))
    for a, t in tot.items(): print('%-6s W=%d C=%d paid=%d' % (a, *t))
    print('W wins vs raw (of %d):' % len(fx), dict(wins))
    for k, (b, Q, row) in per.items():
        print(k, 'max', b, 'Q', Q, ' '.join('%s=%s' % (a, row[a][:3]) for a in row))
