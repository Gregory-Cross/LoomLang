"""bounds.py DELIVERY [fault]: the bounds of PROOFS.md lines 14-23 at shapes and sizes the contributor did not run, and a sharper bound read off the program text.
Per activation of a recursive definition: the dearest path through its branches, non-recursive helpers written out, a recursive call counted as its one event.
W at a width B: every natural operand taken B bits wide. fault: my bound times one half. k100: 100 in place of their 20000."""
import sys, os, random, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from m import *; import certs_pred as K
D = sys.argv[1]; REC = {'list_ok', 'reverse_into', 'heap_meld', 'heap_ok', 'heap_child_ok', 'map_insert', 'map_get', 'map_check', 'set_values', 'count_list', 'chain_walk'}
def ln(xs):
    r = ()
    for x in reversed(xs): r = (x, r)
    return r
def path(doc, B):
    S = {n: d for n, d in doc['program']['definitions'].items()}; memo = {}
    add = lambda *t: tuple(map(sum, zip((0, 0, 0), *t))); lg = 4 * bits(4 * B + 4)
    def f(n):
        if n not in memo: memo[n] = c(S[n]['sites'], S[n]['root'])
        return memo[n]
    def c(s, i):
        z = s[i]; t = z[0]; g = lambda j: c(s, j)
        if t in ('local', 'literal'): return (1, 0, 1)
        if t == 'call': return add((1, 0, 1), *map(g, z[2]), *([] if z[1] in REC else [f(z[1])]))
        if t == 'let': return add(g(z[1]), g(z[2]))
        if t == 'tuple': j = len(z[1]) + 1; return add((j + (j - 1) * B, j, 1), *map(g, z[1]))
        if t == 'length': return add((1 + B, 3, 1), g(z[1]))
        if t == 'get': return add((2 * B + 1, 0, 1), g(z[1]), g(z[2]))
        if t == 'prim': return add((5 * B + 3 + lg, B, 1) if z[1] == 'add' else (4 * B + 4 + lg, 2, 1), g(z[2][0]), g(z[2][1]))
        if t == 'case_of': b = [g(j) for _, j in z[3]]; return add(g(z[1]), tuple(max(x) for x in zip(*b)))
    return f
def fib(h, lo=0, v=1):
    """thinnest AVL tree of height h, keys lo.., the heavy side on the right; returns tree, next key"""
    if h == 0: return (), lo
    if h == 1: return (lo, v, 1, (), ()), lo + 1
    l, k = fib(h - 2, lo, v); r, e = fib(h - 1, k + 1, v); return (k, v, h, l, r), e
def full(r, a=0): return () if r == 0 else (a, r, full(r - 1, a + 1), full(r - 1, a + 1))
def size(h, i): return 0 if h == () else 1 + size(h[i], i) + size(h[i + 1], i)
def main():
    P = {f[:-5]: load(D, f[:-5]) for f in sorted(os.listdir(D + '/PROGRAMS'))}; half = .5 if 'fault' in sys.argv else 1; rnd = random.Random(20427)
    fl = lambda x: x.bit_length() - 1; worst = {}; viol = {}; cnt = {}
    def chk(op, args, act, theirs, B):
        """act = number of recursive activations by definition, theirs = their event bound"""
        v, (W, C, E) = P[op].run(*args); f = path(P[op].doc, B); q = f('main'); up = [sum(x) for x in zip((1, 0, 1), q, *[tuple(k * x for x in f(n)) for n, k in act.items()])]; up = [x * half for x in up]
        cnt[op] = cnt.get(op, 0) + 1; a = E <= theirs and W <= 100 * (B + 4) * theirs and C <= (B + 6) * theirs; b = W <= up[0] and C <= up[1] and E <= up[2]
        viol.setdefault(op, [0, 0]); viol[op][0] += not a; viol[op][1] += not b
        r = (E / up[2], W / up[0], C / up[1], theirs / E, 100 * (B + 4) * theirs / W); o = worst.get(op, (0, 0, 0, 1e99, 1e99)); worst[op] = tuple(max(x, y) for x, y in zip(o[:3], r)) + tuple(min(x, y) for x, y in zip(o[3:], r[3:])); return v, (W, C, E)
    k0 = 100 if 'k100' in sys.argv else 20000; hmax = 0
    for w in (1, 40, 1000):   # width of values; keys stretched by a shift of w bits
        st = lambda x: () if x == () else (x[0] << w, x[1], x[2], st(x[3]), st(x[4]))
        for h in range(0, 19 if w == 1 else 13):
            t, e = fib(h); t = st(t); n = e; B = bits(max(e, 1) << w) + 3; hmax = max(hmax, h)
            assert K.tall(t) == h
            for k in {0, (e - 1) << w if e else 0, e << w, (e // 2 << w) + 1}:
                v, _ = chk('map_insert', (t, k, (1 << w) - 1), {'map_insert': h + 1}, k0 * (2 * fl(n + 2) + 3), B); chk('map_get', (t, k), {'map_get': h + 1}, k0 * (2 * fl(n + 2) + 3), B)
                if h < 13: assert K.ism(v)
            if h < 15: chk('map_ok', (t,), {'map_check': 2 * n + 1}, 2 * k0 * (2 * n + 2), B); chk('set_ok', (t,), {'map_check': 2 * n + 1, 'set_values': 2 * n + 1}, 2 * k0 * (2 * n + 2) * 2, B)
        sh = lambda x: () if x == () else (x[0] << w, x[1], sh(x[2]), sh(x[3]))
        def odd(r, a): return () if r == 0 else (2 * a + 1, r, odd(r - 1, a + 1), odd(r - 1, a + 1))
        for r in range(0, 13):   # both right spines as long as the sizes allow, keys interlaced: r1 + r2 steps
            x, y = sh(full(r)), sh(odd(r, 0)); n = 2 * (2 ** r - 1); B = 8 + w
            def ev2(h): return () if h == () else (h[0] * 2, h[1], ev2(h[2]), ev2(h[3]))
            chk('heap_meld', (ev2(x), y), {'heap_meld': 2 * r + 1}, k0 * (2 * fl(n + 1) + 2), B); chk('heap_pop', ((0, r + 1, x, x),), {'heap_meld': 2 * r + 1}, k0 * (2 * fl(n + 2) + 2), B)
            chk('heap_push', (x, 1 << w + 5), {'heap_meld': r + 2}, k0 * (2 * fl(n // 2 + 2) + 2), B)
            if r < 11: chk('heap_ok', (x,), {'heap_ok': n // 2 + 1, 'heap_child_ok': n}, k0 * (n + 2), B)
        for n in (0, 1, 7, 300, 4000):
            xs = ln([(1 << w) - 1 - (i & 1 if w > 1 else 0) for i in range(n)]); chk('queue_pop', ((((0, ()), xs)),), {'reverse_into': n + 1}, k0 * (n + 2), w + 3); chk('queue_ok', (((1, ()), xs),), {'list_ok': n + 3}, k0 * (n + 3), w + 3)
    print('text bound = dearest path per activation x activations; numbers are extremes over the runs (keys up to 1000 bits, thin AVL trees up to height %d, interlaced full heaps)' % hmax)
    print('op | runs | their bound broken | my text bound broken | largest share of my bound: events W C | smallest slack of theirs: events W')
    for o in worst: a = worst[o]; print(o, '|', cnt[o], '|', *viol[o], '| %.2f %.2f %.2f | %.0f %.0f' % a)
    print('events per activation, dearest path:', {n: path(P[o].doc, 1)(n)[2] for o, n in [('map_insert', 'map_insert'), ('map_get', 'map_get'), ('map_ok', 'map_check'), ('set_ok', 'set_values'), ('heap_meld', 'heap_meld'), ('heap_ok', 'heap_ok'), ('heap_ok', 'heap_child_ok'), ('queue_pop', 'reverse_into'), ('queue_ok', 'list_ok')]}, '(they take 20000)')
    # queue: exact prices, then the same rear reversed again and again
    b = lambda op, *a: P[op].run(*a)[1]
    e = b('queue_push', ((), ()), 0); q0 = b('queue_pop', ((0, ()), ())); q1 = b('queue_pop', ((0, ()), (0, ()))); r0 = b('queue_pop', ((0, (0, ())), ())); u0 = b('queue_push', ((0, ()), ()), 0); bad = 0
    for _ in range(400):
        a, r = [[rnd.getrandbits(rnd.choice([1, 9, 90, 700])) for _ in range(rnd.randrange(lo, 30))] for lo in (2, 0)]; v = rnd.getrandbits(40); s = sum(map(bits, r)); n = len(r); x = bits(a[0])
        bad += b('queue_push', (ln(a), ln(r)), v) != (u0[0] - 1 + bits(v), u0[1], u0[2]); bad += b('queue_push', ((), ()), v) != (e[0] - 2 + 2 * bits(v), e[1], e[2]); bad += b('queue_pop', (ln(a), ln(r))) != (r0[0] - 1 + x, r0[1], r0[2])
        bad += b('queue_pop', (ln(a[:1]), ln(r))) != (q0[0] - 1 + x + (q1[0] - q0[0] - 1) * n + s, q0[1] + (q1[1] - q0[1]) * n, q0[2] + (q1[2] - q0[2]) * n)
    print('queue, exact (W C events), sum = widths of the moved values:'); print('  push, front not empty: %d + bits(v), %d, %d; push on empty: %d + 2 bits(v), %d, %d' % (u0[0] - 1, *u0[1:], e[0] - 2, *e[1:]))
    print('  pop, two or more in front: %d + bits(x), %d, %d; pop, one in front, n behind: %d + bits(x) + %d n + sum, %d + %d n, %d + %d n; 1600 random checks, wrong %d' % (r0[0] - 1, *r0[1:], q0[0] - 1, q1[0] - q0[0] - 1, q0[1], q1[1] - q0[1], q0[2], q1[2] - q0[2], bad))
    for n in (10, 100, 1000): old = ((0, ()), ln([1] * n)); one = b('queue_pop', old)[2]; print('  the same version (1 in front, %d behind) popped %d times: %d events; one line of history with as many updates: %d' % (n, n, n * one, one + (n - 1) * r0[2]))
    # growth of the examples
    for n in (1000, 4000, 16000): W, C, E = b('direct_chain', n); L = math.log2(n); print('direct chain n = %d: events/(n log n) %.1f, W/(n log n) %.0f, W/(n log^2 n) %.1f' % (n, E / n / L, W / n / L, W / n / L / L))
    row = {}
    for n in range(60, 129): xs = ln(list(range(n))); row[n] = [x < y for x, y in zip(b('count_list', xs, ()), b('assoc_count', xs, ()))]
    for i, k in enumerate(('W', 'C', 'events')): w = [n for n in row if row[n][i]]; print('counting 0..n-1, n = 60..128: map cheaper in', k, 'from n =', w[0], 'and at every later n' if w == list(range(w[0], 129)) else 'not steadily')
big(main)
