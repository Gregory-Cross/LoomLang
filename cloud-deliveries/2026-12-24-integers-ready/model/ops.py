"""PROPOSED. One operation at a time, as PAGE.md says: result, price, possible constructions, digits read.
A number is a Python int. A tuple is ('T', (...)), a case is ('C', choice, count, number, payload)."""
EMPTY = ('T', ())
NONE = ('C', 'option', 2, 0, EMPTY)
OPS = ('add', 'sub', 'minus', 'mul', 'divmod', 'compare', 'shl', 'shr', 'and', 'or', 'xor')
FAULT = None                          # faults.py plants one here

def is_num(v): return isinstance(v, int)
def mark(z): return int(z < 0)
def place(z):
    if FAULT == 'sign-and-size': return abs(z)
    return -1 - z if z < 0 else z
def bits(n): return max(1, n.bit_length())
def width(z): return bits(place(z))
def h(v): return width(v) if is_num(v) else 1

class Quote:
    """row, its kind ('sized', 'paired', 'work'), price w and c, letters, S, digits read, result"""
    def __init__(q, row, kind, w, c, result, S=None, size=(), emit=(), certified=False, **letters):
        q.row, q.kind, q.w, q.c, q.result, q.S = row, kind, w, c, result, S
        q.size, q.emit, q.certified, q.letters = list(size), list(emit), certified, letters

def settle(q, W, C):
    """What happens at the grant (W, C): ('paid', left) or (check that refuses, deficits)."""
    if q.certified: return 'WorkCheck', (None, short(q, C))
    if q.w > W:
        return ('WorkCheck' if q.kind != 'paired' else 'PairCheck',
                (q.w - W, short(q, C) if q.kind == 'sized' else max(0, q.c - C)))
    if q.c > C:
        return ('ConstructionCheck' if q.kind == 'sized' else 'PairCheck'), (0, q.c - C)
    return 'paid', (W - q.w, C - q.c)

def ends(S): return (S[0], S[-1]) if isinstance(S, (range, tuple)) else (min(S), max(S))

def short(q, C):
    D = {max(0, s - C) for s in ends(q.S)}
    return D.pop() if len(D) == 1 else None

def span(lo, hi): return range(lo, hi + 1)
def rng(who, first, last, sweep): return (who, first, last, sweep)

def sum_widths(a, b, same):           # possible widths of a sum, by the widths and whether the marks agree
    m = max(a, b)
    if same: return {a + 1} if a == b >= 2 else {m, m + 1}
    return span(1, max(1, a - 1)) if a == b else span(1, m) if abs(a - b) == 1 else {m - 1, m}

def quote(op, x, y, W=None):
    if not (is_num(x) and is_num(y)):
        return Quote(op + '.wrong-kind', 'work', h(x) + h(y) + 1, 0, NONE)
    s, t, a, b = mark(x), mark(y), width(x), width(y)
    X, Y, m, some = place(x), place(y), max(a, b), s or t
    both = [rng(1, 0, a - 1, 'column'), rng(2, 0, b - 1, 'column')]
    name = op + ('.integer' if some else '.natural')

    if op in ('add', 'sub', 'minus'):
        p = bits(2 * (a + b + 2))
        z = x + y if op == 'add' else x - y
        if op == 'minus': name = 'minus.integer'
        if op == 'sub' and FAULT != 'sub-goes-below': z = max(0, z)
        R = a if op == 'sub' and not some else m + 1
        if op == 'add': S = sum_widths(a, b, s == t)
        elif op == 'minus' or s < t: S = sum_widths(a, b, s != t)
        elif s > t: S = {1}
        elif s: S = sum_widths(a, b, False) if a <= b else {1}
        else: S = span(1, 1) if a < b else sum_widths(a, b, False)
        T, g = 4 * p, 2 * (m + 1)
        return Quote(name, 'sized', a + b + R + T + g, width(z), z, S, both, both, R=R, p=p, T=T, g=g)

    if op == 'compare':
        p, c = bits(2 * (a + b + 2)), 2
        o = 0 if x < y else 1 if x == y else 2
        if FAULT == 'order-by-place': o = 0 if X < Y else 1 if X == Y else 2
        head = s != t or a != b
        low = max((X ^ Y).bit_length() - 1, 0)
        reads = [] if head else [rng(1, a - 1, low, 'compare'), rng(2, a - 1, low, 'compare')]
        g = 1 if head else 1 + 2 * m
        return Quote('compare.' + ('different' if head else 'same') + '-width', 'paired', a + b + 3 + 4 * p + g, c,
                     ('C', 'order', 3, o, EMPTY), None, (), reads, R=3, p=p, T=4 * p, g=g)

    if op == 'mul':
        z, p, R = x * y, bits(2 * (a + b + 2)), a + b + (s and t)
        T, g = R + 8 * p, a * b + s * b + t * a + 2 * R
        if FAULT == 'product-signs-free': g = a * b + 2 * R
        if not some: S = {1, m} if min(a, b) == 1 else {a + b - 1, a + b}
        elif s and t: S = span(a + b - 1, a + b + 1)
        else:
            neg, non = (a, b) if s else (b, a)
            S = {1, neg} if non == 1 else span(non - 1, non + 1) if neg == 1 else {a + b - 1, a + b}
        return Quote(name, 'sized', a + b + R + T + g, width(z), z, S, both, (), R=R, p=p, T=T, g=g)

    if op == 'divmod':
        p = bits(2 * (a + b + 2))
        if y == 0:
            return Quote('divmod.zero', 'paired', a + b + 4, 3, ('T', (0, x)), R=3, p=p, T=0, g=1)
        r = x % abs(y)
        if FAULT == 'remainder-follows-divisor' and r and y < 0: r += y
        if FAULT == 'cut-toward-zero' and x < 0 and r: r -= abs(y)
        q = (x - r) // y
        pair, c = ('T', (q, r)), 3 + width(q) + width(r)
        if FAULT == 'pair-swapped': pair = ('T', (r, q))
        if a < b and not s:
            R = a + 4
            return Quote('divmod.short', 'paired', a + b + R + 8 * p + R, c, pair, None, (),
                         [rng(1, a - 1, 0, 'remainder-emission')], R=R, p=p, T=8 * p, g=R)
        if a < b:
            R, T, g = b + 4, b + 8 * p, b + b + 4
            S = {b + 3, b + 4} if b >= a + 2 else span(5, b + 4)
            return Quote('divmod.short-integer', 'sized', a + b + R + T + g, c, pair, S,
                         [rng(1, 0, a - 1, 'column'), rng(2, 0, b - 1, 'column')], (), R=R, p=p, T=T, g=g)
        B, K, K1 = b + 1, a - b + 1, a - b + 1 + (s and t)
        R, T = 3 + K1 + b, B + K1 + 8 * p
        g = B + K * (B + 1) + b + t * K1 + R
        if FAULT == 'round-per-dividend-digit': g = B + a * (B + 1) + b + t * K1 + R
        if y == 1: S = span(a + 4, a + 4)
        else: S = span(max(5, a - b + 4 - (t and not s)), R)
        return Quote('divmod.' + ('integer' if some else 'funded'), 'sized', a + b + R + T + g, c, pair, S,
                     [rng(1, a - 1, 0, 'dividend'), rng(2, 0, b - 1, 'divisor')], (), R=R, p=p, T=T, g=g, B=B, K=K)

    if op in ('and', 'or', 'xor'):
        z = {'and': x & y, 'or': x | y, 'xor': x ^ y}[op]
        if FAULT == 'digits-of-the-size' and some:
            z = {'and': abs(x) & abs(y), 'or': abs(x) | abs(y), 'xor': abs(x) ^ abs(y)}[op]
        p = bits(2 * (a + b + 2))
        if op == 'xor' or (op == 'or') == (s == t == 0) and s == t: R = m
        elif s == t: R = min(a, b)
        else: R = (b if s else a) if op == 'and' else (a if s else b)
        if op == 'xor': S = {m} if a != b else span(1, max(1, a - 1))
        elif s == t: S = {m} if R == m and (op == 'or') == (s == 0) else {a} if a == b else span(1, min(a, b))
        else:
            other = a + b - R
            S = {R} if other < R else span(1, max(1, R - 1)) if other == R else span(1, R)
        c, T, g = width(z), 4 * p, R + 1
        size = [rng(i, min(R, v) - 1, c - 1, 'column') for i, v in ((1, a), (2, b)) if min(R, v) >= c]
        emit = [rng(i, 0, min(c, v) - 1, 'column') for i, v in ((1, a), (2, b))]
        return Quote(name, 'sized', a + b + R + T + g, c, z, S, size, emit, R=R, p=p, T=T, g=g)

    # shifts: by k = |y| places, to the left or to the right
    left, k = (op == 'shl') != (t == 1), abs(y)
    lo, hi = (0 if b == 1 else 1 << (b - 1)) + t, (1 << b) - 1 + t
    if FAULT == 'shift-back-ignored': left = op == 'shl'
    if x == 0 and (left or op == 'shl'):
        return Quote(op + '.zero', 'paired', a + b + 1 + 12 + 1, 1, 0, None, (), (), R=1, p=3, T=12, g=1)
    amount = [rng(2, b - 1, 0, 'amount')]
    if left:
        a0 = 0 if x == -1 else a      # the digits of -2^k are k ones
        S = span(max(1, a0 + lo), max(1, a0 + hi))
        if W is not None and b >= bits(W) + 2:
            return Quote(name, 'sized', None, None, None, (max(1, a0 + lo), max(1, a0 + hi)), certified=True)
        R = a + hi
        p = bits(2 * (R + 2))
        c = max(1, a0 + k)
        z = x << k if k < 1 << 22 else None
        return Quote(name, 'sized', a + b + R + 4 * p + b + R + t, c, z, S, amount,
                     [] if x == -1 else [rng(1, 0, a - 1, 'copy')], R=R, p=p, T=4 * p, g=b + R + t)
    z = x >> min(k, a) if k >= a else x >> k
    if FAULT == 'shift-right-to-zero' and x < 0: z = -(-x >> k)
    p = bits(2 * (a + 2))
    if b > bits(a):
        return Quote(name, 'sized', a + b + 1 + 4 * p + 1, 1, z, {1}, (), (), R=1, p=p, T=4 * p, g=1)
    R = max(1, a - lo)
    return Quote(name, 'sized', a + b + R + 4 * p + b + R + t, width(z), z, span(max(1, a - hi), R), amount,
                 [rng(1, k, a - 1, 'copy')] if k < a else [], R=R, p=p, T=4 * p, g=b + R + t)
