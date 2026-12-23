"""Sieve and packing, each with the operations and without them. Written before the author's program text was opened."""
from loomkit import *
from math import isqrt
def marks(n, j): return sum(1 << k for k in range(j*j, n+1, j))
full = lambda n: sum(1 << k for k in range(2, n+1))

def sieve_with(n, last='xor'):          # input: the mask of already marked numbers
    ps = []; prev = V('in')
    for j in range(2, isqrt(n)+1):
        ps.append((f'm{j}', ('if0', O('and', prev, 1 << j), O('or', prev, marks(n, j)), prev))); prev = V(f'm{j}')
    return lets(ps, O(last, L(full(n)), prev))

def sieve_tables(n, k=6):               # no and/or/xor/shl/shr: pieces of k digits, tables of 2^k entries; n+1 <= 4k, sqrt n < k
    N = 1 << k; idt = tuple(range(N))
    ps = [('d', O('divmod', V('in'), N*N)), ('l', O('divmod', G(V('d'), 1), N)), ('u', O('divmod', G(V('d'), 0), N)),
          ('a0', G(V('l'), 1)), ('a1', G(V('l'), 0)), ('a2', G(V('u'), 1)), ('a3', G(V('u'), 0))]
    now = 'a'
    for j in range(2, isqrt(n)+1):
        M = marks(n, j); mk = tuple(tuple(c | (M >> (k*i)) % N for c in range(N)) for i in range(4)); keep = (idt,)*4
        ps.append((f'r{j}', G(L(tuple(keep if c >> j & 1 else mk for c in range(N))), V(now+'0'))))
        nx = f'b{j}_'
        for i in range(4): ps.append((nx+str(i), G(G(V(f'r{j}'), i), V(now+str(i)))))
        now = nx
    F = full(n); out = None
    for i in range(4):
        t = G(L(tuple(((F >> (k*i)) % N & ~c) << (k*i) for c in range(N))), V(now+str(i)))
        out = t if out is None else O('add', out, t)
    return lets(ps, out)

sieve_literal = lambda n: L(full(n) & ~sum(1 << j for j in range(2, n+1) if any(j % d == 0 for d in range(2, j))))

def pack_with(n):                       # input: (x, y), both below 2^n
    return ('let', 'p', O('or', G(V('in'), 0), O('shl', G(V('in'), 1), n)), ('tup', [O('and', V('p'), 2**n-1), O('shr', V('p'), n)]))
def pack_without(n):                    # one product, one sum, one division gives both fields
    return ('let', 'd', O('divmod', O('add', G(V('in'), 0), O('mul', G(V('in'), 1), 2**n)), 2**n), ('tup', [G(V('d'), 1), G(V('d'), 0)]))
def pack_table(n):                      # 2^(2n) entries, for small n
    pk = tuple(tuple(x | y << n for y in range(2**n)) for x in range(2**n)); un = tuple((p % 2**n, p >> n) for p in range(4**n))
    return G(L(un), G(G(L(pk), G(V('in'), 0)), G(V('in'), 1)))
IN = {'sieve': 1 << 4 | 1 << 9 | 1 << 15 | 1 << 22, 'pack16': (50000, 40000), 'pack4': (13, 9)}
CASES = [('sieve22 with', sieve_with(22), IN['sieve']), ('sieve22 with, last step sub', sieve_with(22, 'sub'), IN['sieve']),
         ('sieve22 without, tables', sieve_tables(22), IN['sieve']), ('sieve22 without, constant', sieve_literal(22), IN['sieve']),
         ('pack16 with', pack_with(16), IN['pack16']), ('pack16 without', pack_without(16), IN['pack16']),
         ('pack4 with', pack_with(4), IN['pack4']), ('pack4 without', pack_without(4), IN['pack4']), ('pack4 table', pack_table(4), IN['pack4'])]
if __name__ == '__main__':
    import sys
    bad = 0
    for name, e, i in CASES:
        v, W, C, n, log = model(e, i)
        print(name, '| answer', v, '| W/C', W, C, '| events', n)
        if '-v' in sys.argv: print('   ', ' '.join(f'{a}={w}' for a, w, c in log if a != 'read'), '+ reads', sum(a == 'read' for a, w, c in log))
        if len(sys.argv) > 1 and sys.argv[1].endswith('.mjs'):
            got = e4(document(e, i), sys.argv[1]); ok = got == (v, W, C, n); bad += not ok; print('    evaluator', 'AGREES' if ok else f'DIFFERS {got}')
    if len(sys.argv) > 1 and sys.argv[1].endswith('.mjs'): print('compared', len(CASES), 'differ', bad); sys.exit(bad > 0)
