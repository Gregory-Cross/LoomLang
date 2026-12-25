"""My own caps, worked out from the programs alone before any delivery was opened. 01-BEFORE.md says how. Each returns (work, construction)."""
def b(n): return n.bit_length() or 1
def q(w): return b(w+1)+2            # 4q is the last part of the price of an operation on two numbers of at most w digits
def cmp(w): return 4*w+4+4*q(w)
def cmp1(w): return w+7+4*q(w)       # against a number of one digit
def add(w): return 5*w+3+4*q(w)
def sub1(w): return 4*w+3+4*q(w)     # minus 1
def mul(x, y): return x*y+5*(x+y)+8*b(2*(x+y+2))
def logic(w): return 4*w+1+4*q(w)
def shl(c, s): r = c+2*s; return c+2*b(s)+2*r+4*b(2*(r+2))      # c digits, moved by at most s

def refutation(clauses, steps):
    """v: the greatest number of a variable. g: digits of the greatest of: clauses + steps + 1, a reference, references in one step + 2."""
    m, s = len(clauses), len(steps); R = sum(len(r) for _, r in steps)
    v = max([1]+[abs(x) for c in clauses for x in c]+[abs(x) for c, _ in steps for x in c])
    g = b(max([m+s+1]+[x for _, r in steps for x in r]+[len(r)+2 for _, r in steps]))
    P, Q = q(g), q(v)
    W = 86 + m*(6*g+8*P+5*v+8*Q+73) + R*(10*g+8*P+31*v+40*Q+81) + (s+1)*(7*g+4*P+5*v+8*Q+52)
    C = 6 + m*(g+v+8) + R*(g+7*v+8) + (s+1)*(g+v+4)
    return W, C

def pell(d, x, y, a0, period):
    """D: digits of the largest of d, a0 and the numbers of the period. Z: digits of a0 and of every a + 1, added up. X: digits of the larger of x and y."""
    n = len(period); D = max(map(b, [d, a0]+[k for r in period for k in r])); X = max(b(x), b(y))
    Z = b(a0)+sum(b(r[2]+1) for r in period if len(r) == 3); g = b(n+1)
    small = 40                                                                      # an operation on numbers of at most 2 digits, with its reads
    row = (g+4) + 2*small + 3*5 + 3*(3+cmp1(D)+2+small) + (2+cmp(D)) + 2*(2+cmp1(D)) \
        + 2+add(D) + 3+mul(D, D) + cmp(2*D+1) + 1+2*(3+mul(D, D))+add(2*D)+cmp(2*D+1) \
        + 3+mul(D, D)+2+add(D)+cmp(2*D+1) + 2+add(D)+4+add(D)+1+mul(D+1, D)+cmp(2*D+1) \
        + small + 2+add(g)+1+cmp(g) + 2+cmp1(D) + 2+cmp(D)+3+add(D)+cmp(D+1) + 18+add(g)
    a = lambda r: b(r[2]) if len(r) == 3 else 1
    grow = sum(2*(3+mul(w, Z)+1+add(Z)) for w in [b(a0)]+[a(r) for r in period[:-1]])
    end = 8 + 4*small + 4*(3+mul(Z, Z)) + 2*add(2*Z) + 1+add(2*Z+1) + 2*(2+cmp(max(2*Z+2, X))) + small + 10
    head = 40 + 6*6 + 5*(6+cmp1(max(D, X))+small) + 4*small + 3+mul(D, D)+cmp(2*D) + 2*(3+add(D))+mul(D+1, D+1)+cmp(2*D+2) + 20+2*cmp(g+2) + 18
    crow = 60+16*D+2*g
    C = 60+6*D + n*crow + n*4*Z + 14*Z+20
    return head+n*row+grow+end, C

def squares(h, s, P, Ws):
    """n variables, t = 2h - 1, K = t^n. c: digits of the sum of the coefficients of a square, of P, or of a weight, the largest of them."""
    n = max([0]+[len(x) for *_, x in P]+[len(x) for *_, p in Ws for *_, x in p]); t = 2*h-1; K = t**n
    big = max([t]+[e for *_, x in P for e in x]+[e for *_, p in Ws for *_, x in p for e in x])
    size = lambda p: sum(u+v for u, v, _ in p)
    tau, eta, gn = b(big), b(K), b(n)
    c = max([b(size(P))]+[b(size(p)) for *_, p in Ws])
    S = s*(K-1)                                                   # the farthest shift; in a square half of it, since exponents stay below h
    X = max(S+max(c, s)+1, S+2*c+2)                               # digits of the two sums
    H = S//2+c+1                                                  # digits of a square's two halves, put into one number
    wd = max([1]+[b(u+v) for u, v, _ in Ws])
    X = max(X, S+2*c+wd+1)
    g = b(max([len(P), len(Ws)]+[len(p) for *_, p in Ws])); G = lambda g: 2+cmp1(g)+2+sub1(g)+g+4
    def term(shift, w):
        place = n*(G(gn)+2+cmp(tau)+2+mul(tau, eta)+1+add(eta)+5) + 40
        return G(g)+33+10+20+gn+place+1+mul(b(s), eta) + 5+1 + 2*(3+shl(c, shift)+add(w)) + 3+add(c)+add(c+1)
    cterm = lambda shift, w: g+6+gn+n*(gn+2+2+2*eta+2)+4+b(s)+eta + 2*(c+shift+w+1) + 2*c+3
    poly0 = 2*40+12
    Cw = max(s, 2*c)+wd+1
    row = G(g)+33+5+40+5+20+g+poly0+3*5+2+mul(H, H) + 6+2*(1+2+mul(wd, 2*H+1)+add(X)) + 2+add(2*H) + 4+2*mul(H, H)+add(2*H) \
        + 3+2+mul(c+1, c+1)+mul(wd, 2*c+2)+add(Cw)
    crow = g+20+g+6 + 7*H*0 + (2*H) + (2*H+1) + 2*(2*H) + (2*H+1) + 2*(2*H+1+wd) + 2*(X+1) + (2*c+2)+(2*c+2+wd)+(Cw+1)
    W = 150+4*cmp(tau)+3*add(tau) + poly0+20 + len(P)*term(S, X) + len(Ws)*row + sum(len(p) for *_, p in Ws)*term(S//2, H) \
        + 40 + (Cw+2*b(s)+2*Cw+4*b(2*(Cw+2))+cmp1(Cw)+3) + 2+cmp(X)
    C = 60+4*tau+Cw + len(P)*cterm(S, X) + len(Ws)*crow + sum(len(p) for *_, p in Ws)*cterm(S//2, H)
    return W, C
