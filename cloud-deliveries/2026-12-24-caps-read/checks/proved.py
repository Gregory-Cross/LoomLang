"""The proved caps, written as the Lean text has them: Shelf4/Pell/Cap/Whole.lean, Refute/Cap/Whole.lean, Squares/Cap/Whole.lean. Input: the value that run.py's adapt makes."""
def b(n): return n.bit_length() or 1
def q(w): return b(4*w+4)
def add(*ps): return tuple(map(sum, zip(*ps)))
def times(n, p): return n*p[0], n*p[1]

def pell(v):
    d, x, y, mode, a0, rows = v
    def part(n, small, wide):
        w = [1, small*wide+5*(small+wide)+8*q(wide), 5*wide+4*q(wide)+3, 4*wide+4*q(wide)+4, wide+2, wide+1, wide+2]
        c = [0, small+wide, wide+1, 2, 0, wide, 2]
        return sum(i*j for i, j in zip(n, w)), sum(i*j for i, j in zip(n, c))
    B = b(max([4, d, a0, len(rows)]+[k for r in rows for k in r])); X = max(2*B+2, b(max(x, y, mode)))
    out, M = [(1, 0), part([97, 2, 2, 19, 6, 2, 1], B+1, X)], 1
    for a in [a0]+[r[2] for r in rows[:-1]] if rows else []:
        M *= a+1; out.append(part([110, 7, 10, 19, 4, 1, 1], B, max(2*B+2, b(M))))
    Z = b(M); return add(*out, part([40, 4, 3, 7, 0, 0, 1], Z, max(X, 2*Z+2)))

def refutation(v):
    m, T = v; s = len(T)-m; h = sum(len(r)-2 for r in T[m:])
    B = max([2, b(len(T))]+[b(k) for r in T for k in r]+[b(len(r)) for r in T[m:]]); p = q(B)
    return add(times(m+1, (38+25*B+20*p, 3*B+6)), times(h+s+1, (68+54*B+48*p, 8*B+8)), times(s+1, (40+17*B+12*p, 2*B+4)), (29+9*B+4*p, B+2))

def squares(v):
    h, s, P, W = v; t = 2*h-1; terms = [*P, *(u for r in W for u in r[2])]; size = lambda p: sum(u[0]+u[1] for u in p)
    N = max([0]+[len(u[2]) for u in terms]); E = s*(t**N-1); S = E//2
    K = max([size(P)+sum((i+j)*size(p)**2 for i, j, p in W)]+[size(p)**2 for *_, p in W]+[i+j for i, j, _ in W])
    n = b(max([4, 2*h, s, E, t**N-1, N, K, len(P), len(W)]+[len(p) for *_, p in W]))
    U = 2**b(E); shl = lambda S: 3*n+2*b(S)+2*(2**b(S)-1)+4*b(2*(n+2**b(S)-1+2))
    place = n*n+29*n+24*q(n)+31, 3*n+4
    poly = lambda S: (n*n+44*n+32*q(n)+77+2*shl(S)+10*(n+S)+8*q(n+S), 6*n+4*(n+S)+6)
    end = lambda S: (3*(n+S)+4*n+4*q(n)+13, 6)
    square = 2*n*n+62*n+36*q(n)+99+3*(n+S)**2+30*(n+S)+24*q(n+S)+2*n*(n+E)+30*(n+E)+32*q(n+E), 6*n+9*(n+E)+6
    return add(times(sum(len(u[2]) for u in terms), place), times(len(P), poly(E)), times(len(terms)-len(P), poly(S)), end(E), times(len(W), end(S)), times(len(W), square),
               (4*(n+E)+4*q(n+E)+13*n+12*q(n)+20, n+6), (30*n+16*q(n)+71, 5*n+4))
