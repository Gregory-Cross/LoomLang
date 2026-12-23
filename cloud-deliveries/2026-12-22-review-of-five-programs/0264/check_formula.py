"""Exact expectations (Fraction) for the raw program on G(n,1/2); section 7 of the report; day sizes; colour guarantee.
Clique numbers come from subset sums, not from the author's script."""
from fractions import Fraction as F
from math import comb, sqrt
DAY = 86400 * 10**6
def EQ(n): return sum(F(comb(n, k), 2**(k*(k-1)//2)) for k in range(n+1))
def EL(n): return sum(F(comb(n, j) * 2, 2**(j*(j-1)//2)) for j in range(2, n+1))   # all pairs but the last one are edges
def VQ(n):  # exact variance of Q; two cliques of sizes j,k meeting in l vertices; terms beyond size 40 are far below 2^-400 and left out
    m = min(n, 40); p = lambda a: a*(a-1)//2
    s = sum(F(comb(n, j)*comb(j, l)*comb(n-j, k-l), 2**(p(j)+p(k)-p(l))) for j in range(m+1) for k in range(m+1) for l in range(max(0, j+k-n), min(j, k)+1))
    return s - sum(F(comb(n, k), 2**p(k)) for k in range(m+1))**2
def rows(n, Q, L):
    X, S = Q-1, Q-1-n
    return {'top.entry': 1, 'length.tuple': 1, 'compare': n+Q+L+2, 'sub.natural': n, 'add.natural': X, 'tuple.form': X, 'case.form': X, 'get.list': 2*L+3*X+S, 'get.graph': 2*L,
            'call.ordinary': n+1+3*Q+2*X+2*L, 'literal.read': 5+2*n+5*X+3*L+S, 'local.read': 6+5*n+10*Q+12*X+10*L+S}
def paid(n, Q, L): return 30+7*n+42*(Q-1)+20*L
b = lambda x: max(1, x.bit_length())
cmp = lambda x, y: (lambda a, c: a+c+4+4*b(2*(a+c+2))+(2*a if a == c else 0))(b(x), b(y))
add = lambda x, y: (lambda a, c: a+c+3*(max(a, c)+1)+4*b(2*(a+c+2)))(b(x), b(y))
sub = lambda x, y: (lambda a, c: 2*a+c+4*b(2*(a+c+2))+2*(max(a, c)+1))(b(x), b(y))
def work_expect(n, cap):
    """E[W], E[C] exact except for max(k,best): best is k-1 at least (the parent was visited) and at most n. Returns (low W, high W, C)."""
    p = lambda a: a*(a-1)//2
    look = tup = F(0)
    for u in range(n):     # u the last vertex but one: prefix of j-2 vertices below u, v above it; its width enters each look
        w = sum(F(comb(u, j-2)*2, 2**p(j)) for j in range(2, u+3)); look += w*((n-1-u)*b(u) + sum(b(v) for v in range(u+1, n)))
    for v in range(n):     # accepted v with at least one vertex below it
        tup += sum(F(comb(v, j-1), 2**p(j)) for j in range(2, v+2))*(b(v)+4+3)
    N = [F(comb(n, k), 2**p(k)) for k in range(n+1)]; Q, L = sum(N), EL(n)
    fixed = 1+1+b(n)+cmp(n, cap)+sum(cmp(i, 0)+sub(i, 1)+b(i-1)+7 for i in range(1, n+1))+cmp(0, 0)
    r = rows(n, Q, L); reads = r['call.ordinary']+r['literal.read']+r['local.read']
    W = fixed+reads+3*r['get.list']+(4*L+look)+24*L+tup+sum(N[k]*add(k-1, 1) for k in range(1, n+1))
    lo = sum(N[k]*min(cmp(k, x) for x in range(max(0, k-1), n+1)) for k in range(n+1)); hi = sum(N[k]*max(cmp(k, x) for x in range(max(0, k-1), n+1)) for k in range(n+1))
    C = b(n)+2*r['compare']+sum(b(i-1) for i in range(1, n+1))+sum(N[k]*b(k) for k in range(1, n+1))+5*r['tuple.form']
    return W+lo, W+hi, C
if __name__ == '__main__':
    n = 134; Q, L = EQ(n), EL(n); r = rows(n, Q, L)
    assert L == 2*(Q-1-n) and sum(r.values()) == paid(n, Q, L)
    print('n=134: E[Q]', round(Q), 'E[L]', round(L), 'paid', round(paid(n, Q, L)), {k: round(v) for k, v in r.items()})
    an = n+2*Q+2*(Q-1)+2*L+2; le = 1+n+(Q-1); print('site reaches', round(sum(r.values())-1+an+le), ' core lines', round(sum(r.values())+2*an+le+1))
    others = r['call.ordinary']+r['literal.read']+r['local.read']+1
    for name, c, a, s, g, t, w in ('low', 23, 24, 23, 3, 5, 1), ('high', 60, 56, 55, 10, 12, 8):
        print(name, 'W', round(others+1+8+c*r['compare']+a*r['add.natural']+s*n+3*r['get.list']+g*r['get.graph']+t*r['tuple.form']+3*r['case.form']), 'C', round(8+2*r['compare']+5*r['tuple.form']+w*(r['add.natural']+n)))
    lo, hi, C = work_expect(134, 4000); print('sharper: E[W] in', round(lo), round(hi), ' E[C] =', round(C))
    print('Contrasts: K(67,67) cliques', 1+134+67*67, ' edges C(95,2)', 95*94//2, ' half', 67*67, '; half of C(134,2)', 134*133/4)
    for n in (13, 17, 25, 50, 100, 134, 200, 300):
        q = EQ(n); print(f'n={n} E[Q]={float(q):.6g} sd(Q)/E[Q]={sqrt(VQ(n))/float(q):.4f} E[paid]={float(paid(n, q, EL(n))):.5g}', flush=True)
    lo, hi = 300, 900
    while hi-lo > 1:
        m = (lo+hi)//2; q = EQ(m)
        if paid(m, q, 2*(q-1-m)) <= DAY: lo = m
        else: hi = m
    q = EQ(lo); print('RAW, G(n,1/2): largest n with E[paid] <= one day:', lo, ' E[Q]=%.4g E[paid]=%.4g; next %.4g; sd(Q)/E[Q]=%.4f' % (q, paid(lo, q, 2*(q-1-lo)), paid(lo+1, EQ(lo+1), 2*(EQ(lo+1)-2-lo)), sqrt(VQ(lo))/float(q)))
    for d in (-60, -40, -20, 20, 40): m = lo+d; q = EQ(m); print('   n=%d E[paid]=%.4g' % (m, paid(m, q, 2*(q-1-m))))
    n = 1
    while paid(n+1, 2**(n+1), 2**(n+1)-2-n) <= DAY: n += 1
    print('RAW, worst case (complete graph): n =', n, 'paid', paid(n, 2**n, 2**n-1-n), ' next', paid(n+1, 2**(n+1), 2**(n+1)-2-n), ' n=17:', paid(17, 2**17, 2**17-18))
    # colour: upper bound for every graph. A visit whose last vertex is i has at most m=n-1-i candidates; 2^i sets end at i.
    col = lambda m: 2+13*m+23*m*(m+1)//2+20*m*(m-1)//2    # passes<=m (11 and the end 2), at most m(m+1)/2 elements over all passes, each pair looked at once
    up = lambda n: paid(n, 2**n, 2**n-1-n)+5*2**n+15*2**n+col(n)+sum(2**i*col(n-1-i) for i in range(n))
    n = 1
    while up(n+1) <= DAY: n += 1
    print('COLOUR, bound valid for every graph: n =', n, 'at most', up(n), ' next', up(n+1))
