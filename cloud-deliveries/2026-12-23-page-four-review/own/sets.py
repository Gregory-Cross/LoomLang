"""sets.py : (1) S against counting, for every pair of widths up to 6 (7 for the bitwise), all ten rows; c <= R; digits outside the ranges don't matter is NOT checked here.
(2) owner's question: the set of c of a funded division for all pairs a >= b >= 2 up to 64, decided pair by pair: a witness (n,d) that is divided, or a bound that excludes it."""
import e4, itertools
bits = e4.bits
def nums(w): return [0, 1] if w == 1 else range(1 << (w - 1), 1 << w)
def members(S): return set(S['members']) if S['kind'] == 'set' else set(range(S['lower'], S['upper'] + 1)) | ({S['point']} if 'point' in S else set())
OP = {'add': lambda x, y: bits(x + y), 'sub': lambda x, y: bits(max(0, x - y)), 'mul': lambda x, y: bits(x * y), 'shl': lambda x, y: bits(x << y), 'shr': lambda x, y: bits(x >> y), 'and': lambda x, y: bits(x & y), 'or': lambda x, y: bits(x | y), 'xor': lambda x, y: bits(x ^ y),
      'divmod': lambda x, y: 3 + bits(x // y) + bits(x % y)}
inexact = []; n = 0
for op, f in OP.items():
    top = 6 if op != 'shl' else 5
    for a, b in itertools.product(range(1, top + 1), repeat=2):
        if op == 'divmod' and a < b: continue
        got = {f(x, y) for x in nums(a) for y in nums(b) if op != 'divmod' or y}; S = members(e4.setS(op, a, b, 0)); n += 1
        assert got <= S, (op, a, b)
        if got != S: inexact.append((op, a, b))
print(n, 'pairs of a row and widths; S holds every c. Not exact:', len(inexact), 'all divisions with b >= 2:', all(o == 'divmod' and b > 1 for o, a, b in inexact))
def find(a, b, i, j):                   # n with a digits, d with b, bits(q) = i, bits(r) = j ? witness, or None by bounds
    ql, qu = (0, 1) if i == 1 else (1 << (i - 1), (1 << i) - 1); rl, ru = (0, 1) if j == 1 else (1 << (j - 1), (1 << j) - 1); dl, du = 1 << (b - 1), (1 << b) - 1; N0, N1 = 1 << (a - 1), (1 << a) - 1
    dl = max(dl, rl + 1)
    if dl > du or ql * dl + rl > N1 or qu * du + min(ru, du - 1) < N0: return None
    for q in {ql, qu, ql + 1 if ql < qu else ql, (ql + qu) // 2} | ({N0 // dl, N0 // dl + 1, N0 // du, N0 // du + 1, N1 // dl, N1 // du}):
        if not ql <= q <= qu: continue
        for d in {dl, du, (dl + du) // 2} | ({N0 // q, N0 // q + 1, N1 // q, N1 // q - 1} if q else set()):
            if not dl <= d <= du: continue
            lo, hi = max(rl, N0 - q * d), min(ru, d - 1, N1 - q * d)
            if lo <= hi:
                m = q * d + lo; assert divmod(m, d) == (q, lo) and bits(m) == a and bits(d) == b and bits(q) == i and bits(lo) == j; return m, d
    return 'open'
exc = []; opens = 0; pairs = 0; loose = 0
for a in range(2, 65):
    for b in range(2, a + 1):
        K = a - b + 1; got = set(); op = set(); pairs += 1
        for i in range(1, K + 1):
            for j in range(1, b + 1):
                w = find(a, b, i, j)
                if w == 'open': op.add(3 + i + j)
                elif w: got.add(3 + i + j)
        opens += len(op - got); want = set(range(max(5, a - b + 4), a + 5)); loose += got != set(range(5, a + 5))
        if got != want: exc.append((a, b, sorted(want ^ got)))
print(pairs, 'pairs of widths up to 64, undecided', opens, '; other than max(5,a-b+4)..a+4:', exc, '; today\'s 5..R not exact for', loose)
print('counted, a <= 9:', [(a, b) for a in range(2, 10) for b in range(2, a + 1) if {OP['divmod'](x, y) for x in nums(a) for y in nums(b)} != set(range(max(5, a - b + 4), a + 5))])
# (3) DIVISION: carry out the schedule on digits, count the actions
def schedule(n, d):
    a, b = bits(n), bits(d); B = b + 1; K = a - b + 1; done = skipped = 0; widths = None; reads = {'dividend': [], 'compare': set(), 'subtract': set()}
    for ps in (1, 2):
        buf = [0] * B; dv = []; notq = notr = 0; qd = {}; rd = {}
        for i in range(B - 1, -1, -1):
            if i <= b - 2: buf[i] = n >> (i + K) & 1; dv.append(i + K)
            done += 1
        val = lambda: sum(x << i for i, x in enumerate(buf)); assert val() < d
        for k in range(K - 1, -1, -1):
            for i in range(B - 1, 0, -1): buf[i] = buf[i - 1]
            buf[0] = n >> k & 1; dv.append(k); done += B; rel = 0
            for i in range(B - 1, -1, -1):
                y = d >> i & 1 if i < b else 0
                if not rel and buf[i] != y: rel = 1 if buf[i] > y else -1
            done += B; x = int(rel >= 0)
            if x:
                br = 0
                for i in range(B): t = buf[i] - (d >> i & 1 if i < b else 0) - br; br = int(t < 0); buf[i] = t & 1
                done += B; assert br == 0
            else: skipped += B
            done += 1; assert val() < d
            if ps == 1 and not notq and (x or k == 0): notq = k + 1
            if ps == 2 and k < widths[0]: qd[k] = x
        for i in range(b - 1, -1, -1):
            done += 1
            if ps == 1 and not notr and (buf[i] or i == 0): notr = i + 1
            if ps == 2 and i < widths[1]: rd[i] = buf[i]
        assert dv == list(range(a - 1, -1, -1))
        if ps == 1: widths = notq, notr
    q, r = sum(x << i for i, x in qd.items()), sum(x << i for i, x in rd.items()); done += 3
    assert (q, r) == divmod(n, d) and widths == (bits(q), bits(r)) and len(qd) + len(rd) + 3 == 3 + bits(q) + bits(r) <= a + 4 and buf[b] == 0
    N = 6 * K * B + 2 * K + 4 * B + 1; assert done + skipped == N == 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3 and skipped == 2 * B * (K - bin(q).count('1')); return 1
print('schedule of DIVISION carried out for', sum(schedule(n, d) for n in range(256) for d in range(1, 256) if bits(n) >= bits(d)), 'divisions: result, widths, digits read, N and skipped as stated')
