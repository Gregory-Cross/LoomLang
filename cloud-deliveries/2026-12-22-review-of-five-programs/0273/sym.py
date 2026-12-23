"""134/344 spot check of the report's raw and B intervals with own prices (meter.nat) and the stated assumptions L=2S, T=floor((n+1)X/2)."""
import sys; sys.path.insert(0, '.'); from meter import nat, bt
def rng(op, A, D):
    ws = [nat(op, 2**a-1, 2**d-1)[1] for a in A for d in D]; return min(ws), max(ws)
for n, Q in ((134, 2700000), (344, 890000000)):
    X = Q-1; S = X-n; L = 2*S; T = (n+1)*X//2; F = T-X; m = bt(n); G = range(1, m+1); M = range(1, n+1)
    unit = (1+1+n+1+3*Q+2*X+2*L) + (5+2*n+5*X+3*L+S) + (6+5*n+10*Q+12*X+10*L+S) - 1  # calls+literals+locals+top
    rows = [(1, (1+m, 1+m)), (n+Q+L+2, rng('compare', G, G)), (n, rng('sub', G, [1])), (X, rng('add', G, [1])), (X, (5, m+4)), (X, (3, 3)), (2*L+3*X+S, (3, 3)), (2*L, (3, m+2))]
    lo = unit+sum(k*a for k, (a, b) in rows); hi = unit+sum(k*b for k, (a, b) in rows)
    unitB = 1+3*Q+2*X+F+5+Q+4*X+2*T+2*F+4+10*Q+15*X+2*F+T
    rB = [(1, (1+m,)*2), (1, (nat('compare', n, n)[1],)*2), (Q, rng('compare', G, G)), (Q+X, rng('compare', M, [1])), (T, rng('compare', [1], [1])),
          (1, (nat('shl', 1, n)[1],)*2), (1, (nat('sub', 2**n, 1)[1],)*2), (X+F, rng('add', G, [1])), (X, rng('shl', [1], G)), (X, rng('xor', M, M)), (X, rng('and', M, M)), (X, (3, m+2)),
          (T, rng('and', M, [1])), (F, rng('shr', M, [1]))]
    print(n, 'raw W', lo, hi, '| B W', unitB+sum(k*a for k, (a, b) in rB), unitB+sum(k*b for k, (a, b) in rB))
