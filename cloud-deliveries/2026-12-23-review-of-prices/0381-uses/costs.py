"""What each operation costs when it is expressed by the others: work at table E4-b (mine), widths 8, 64, 512.
x = alternating digits 1010.., y = 1100.. (both of full width n; and, or, xor get all four digit pairs). Reads of locals and literals counted (1 each)."""
from loomkit import *
import sys
def cost(e, x, y):
    v, W, C, n, log = model(e, (x, y)); return v, W-1-GETS(x, y)
def GETS(x, y): return 2*(1+1+2+1)-0             # the two lets that open the pair: read, literal, get(3)
wrap = lambda body, more=(): lets([('x', G(V('in'), 0)), ('y', G(V('in'), 1))]+list(more), body)
x, y, a, s = V('x'), V('y'), V('a'), V('s')
HALF = {'shr': lambda e: O('shr', e, 1), 'divmod': lambda e: G(O('divmod', e, 2), 0)}
def ways(n, k):                                    # k = the shift amount, known when the program is written
    AND, OR, XOR = O('and', x, y), O('or', x, y), O('xor', x, y); P = 1 << k
    return [
    ('and', AND, lambda x, y: x & y, [('x+y-or', O('sub', O('add', x, y), OR)), ('(x+y-xor) shr 1', HALF['shr'](O('sub', O('add', x, y), XOR))), ('(x+y-xor) divmod 2', HALF['divmod'](O('sub', O('add', x, y), XOR)))]),
    ('or', OR, lambda x, y: x | y, [('x+y-and', O('sub', O('add', x, y), AND)), ('xor+and', O('add', XOR, AND))]),
    ('xor', XOR, lambda x, y: x ^ y, [('or-and', O('sub', OR, AND)), ('x+y-and-and', ('let', 'a', AND, O('sub', O('sub', O('add', x, y), a), a)))]),
    (f'shl by {k}', O('shl', x, k), lambda x, y: x << k, [('mul by 2^k', O('mul', x, P))]+([('k doublings', dbl(k))] if k <= 64 else [])),
    (f'shr by {k}', O('shr', x, k), lambda x, y: x >> k, [('divmod by 2^k', G(O('divmod', x, P), 0))])]
def dbl(k):
    e = x
    for i in range(k): e = ('let', 'x', e, O('add', V('x'), V('x')))
    return e
nib = 4; TAB = tuple(tuple(u & v for v in range(16)) for u in range(16))
def split_and(n, cut):                             # and by halving both operands down to 4 digits, a 16x16 table, and joining
    c = [0]
    def rec(p, q, n):
        if n <= nib: return G(G(L(TAB), V(p)), V(q))
        k = n//2; c[0] += 1; i = c[0]; ps = []
        for v in (p, q):
            if cut == 'divmod': ps += [(f'd{v}{i}', O('divmod', V(v), 1 << k)), (f'h{v}{i}', G(V(f'd{v}{i}'), 0)), (f'l{v}{i}', G(V(f'd{v}{i}'), 1))]
            else: ps += [(f'h{v}{i}', O('shr', V(v), k)), (f'l{v}{i}', O('sub', V(v), O('shl', V(f'h{v}{i}'), k)))]
        hi, lo = rec(f'h{p}{i}', f'h{q}{i}', k), rec(f'l{p}{i}', f'l{q}{i}', k)
        return lets(ps, O('add', O('shl', hi, k) if cut == 'shifts' else O('mul', hi, 1 << k), lo))
    return rec('x', 'y', n)
def muldiv(n):                                     # digit-by-digit product and quotient from add, sub, shifts, and, compare; hand-counted loop, straight-line, no calls
    X, Y = (1 << n)-1-(1 << n)//3, (1 << n)-1-(1 << n)//5; W = 0; acc = 0
    for i in reversed(range(n)):
        w, _, acc = price('add', acc, acc); W += w+2; w, _, t = price('and', Y, 1 << i); W += w+2; w, _, _ = price('compare', t, 0); W += w+1
        if t: w, _, acc = price('add', acc, X); W += w+2
    assert acc == X*Y; wm = price('mul', X, Y)[0]+2
    N = X*Y+X//3; r, q, D = N, 0, 0
    for i in reversed(range(n)):
        w, _, T = price('shl', Y, i); D += w+2; w, _, o = price('compare', r, T); D += w+2
        if o[1] != 0: w, _, r = price('sub', r, T); D += w+2; w, _, q = price('add', q, 1 << i); D += w+2
    assert (q, r) == divmod(N, Y); return wm, W, price('divmod', N, Y)[0]+2, D
if __name__ == '__main__':
    tool = sys.argv[1] if len(sys.argv) > 1 else None; ran = 0
    for n in (8, 64, 512):
        x0, y0 = int('10'*(n//2), 2), int('1100'*(n//4), 2); print(f'width {n}')
        def show(name, e, want):
            global ran
            e = wrap(e); v, w = cost(e, x0, y0); assert v == want, (name, n)
            if tool and n < 512:
                m = model(e, (x0, y0)); got = e4(document(e, (x0, y0)), tool); ran += 1; assert got == m[:4], (name, n, got, m[:4])
            return w
        for k in (n//2, 1):
            for name, native, f, others in ways(n, k):
                if k == 1 and not name.startswith('sh'): continue
                w = show(name, native, f(x0, y0)); print(f'  {name}: {w};', '; '.join(f'{o} {show(o, e, f(x0, y0))} (x{show(o, e, f(x0, y0))/w:.1f})' for o, e in others))
        w = show('and', O('and', x, y), x0 & y0)
        for c in ('shifts', 'divmod'): z = show(c, split_and(n, c), x0 & y0); print(f'  and without and/or/xor, halving by {c}, table of 256: {z} (x{z/w:.1f})')
        m, mm, d, dd = muldiv(n); print(f'  mul({n},{n}): {m}; by add, and, compare {mm} (x{mm/m:.1f}); divmod({2*n},{n}): {d}; by shl, compare, sub, add {dd} (x{dd/d:.1f})  [counted, not run]')
    if tool: print('evaluator runs equal in answer, W, C, events:', ran)
