"""PROPOSED. Carries out the steps of STEPS.md digit by digit, counts them and compares with ops.py:
result, count of steps = g of the price, every place read inside the ranges of the price, every cell inside its room.
A step sees at most one digit of each operand. usage: python3 steps.py [widest places, default 6]"""
import random, sys
from ops import OPS, mark, place, quote, width

class Digits:
    """The digits of a place. Notes which were read; at most one in a step."""
    def __init__(s, z, who, log): s.n, s.a, s.who, s.log = place(z), width(z), who, log
    def __getitem__(s, i):
        if i >= s.a: return 0                                       # no digit there: nothing is read
        s.log.append((s.who, i)); return s.n >> i & 1

def number(row, cells):                                             # lowest digit first; width noted beside
    n = sum(d << i for i, d in enumerate(cells)); return -1 - n if row else n

def add_like(x, y, turn, log, cut=False):
    """x+y, or x-y with turn=1: columns 0..m, twice."""
    X, Y = Digits(x, 1, log), Digits(y, 2, log)
    s, t, m, n = mark(x), mark(y) ^ turn, max(X.a, Y.a), 0
    def sweep():
        c, out, note, old = turn, [], 0, 0
        for i in range(m + 1):
            v = (X[i] ^ s) + (Y[i] ^ t) + c
            d, c = v & 1, v >> 1
            if i and d != old: note = i                             # the last place where the digit changes
            old = d; out.append(d)
        row = s if s == t else old                                  # equal marks: that mark; else the digit of column m
        if old != row: note = m + 1
        return out, row, max(1, note)
    out, row, w = sweep(); n += m + 1
    zero = cut and row == 1
    out, _, _ = sweep(); n += m + 1
    if zero: return 0, n
    assert w == len(out[:w]) and all(d == row for d in out[w:])
    return number(row, [d ^ row for d in out[:w]]), n

def product(x, y, log):
    X, Y, s, t, n = Digits(x, 1, log), Digits(y, 2, log), mark(x), mark(y), 0
    a, b = X.a, Y.a
    zero = x == 0 or y == 0                                         # from the zero marks
    row = 0 if zero else s ^ t
    R, c, kept, top = a + b + (s & t), (s & t) - row, [], 0         # the carry begins as 1, 0 or -1
    for k in range(R):
        v = c
        for i in range(max(0, k - b + 1), min(k, a - 1) + 1): v += X[i] & Y[k - i]; n += 1
        if s and k < b: v += Y[k]; n += 1
        if t and k < a: v += X[k]; n += 1
        assert -1 <= v < 2 * (a + b + 2)
        kept.append(v & 1); c = v >> 1; n += 1
        if kept[-1]: top = k
    assert c == 0
    n += R
    return number(row, kept[:top + 1]), n

def division(x, y, log):
    N, D, s, t, n = Digits(x, 1, log), Digits(y, 2, log), mark(x), mark(y), 0
    a, b = N.a, D.a
    if a < b:
        if not s:
            r = [N[i] for i in range(a - 1, -1, -1)][::-1]
            return (0, number(0, r)), a + 4
        r, c = [], t                                                # y' - x' - 1 + t, column by column
        for i in range(b):
            v = D[i] + (N[i] ^ 1) + c; r.append(v & 1); c = v >> 1; n += 1
        return (1 if t else -1, number(0, r)), n + b + 4
    B, K = b + 1, a - b + 1
    buf, q = [0] * B, [0] * (K + (s & t))
    for i in range(B - 1, -1, -1):
        if i <= b - 2: buf[i] = N[i + K]
        n += 1
    for k in range(K - 1, -1, -1):
        neg = buf[-1]; sub = 1 - neg
        c, kept = sub ^ t, None                                     # the divisor is y' + t: its +1 goes into the carry
        for i in range(B):
            low = N[k] if i == 0 else kept
            kept = buf[i]
            v = low + (D[i] ^ sub) + c
            buf[i] = v & 1; c = v >> 1; n += 1
        q[k] = 1 - buf[-1]; n += 1
        signed = sum(d << i for i, d in enumerate(buf)) - (buf[-1] << B)
        assert -abs(y) <= signed < abs(y)
    neg, c, r = buf[-1], 0, []
    c = t if neg != s else 0
    for i in range(b):                                              # the remainder r', or |y|-1-r' for a negative x
        if neg and not s: v = buf[i] + D[i] + c                     # s' + |y|
        elif s and not neg: v = (buf[i] ^ 1) + D[i] + c              # |y| - 1 - s'
        else: v = buf[i] ^ s                                        # s', or -1 - s'
        r.append(v & 1); c = v >> 1 if neg != s else 0; n += 1
    row = s ^ t
    if t:                                                           # one sweep over the quotient: +1 or -1
        c, some = 1, any(q)
        if not s and not some: row, c = 0, 0
        for i in range(len(q)):
            v = q[i] + c if s else q[i] - c
            q[i] = v & 1; c = v >> 1 if s else int(v < 0); n += 1
        assert c == 0
    return (number(row, q), number(0, r)), n + len(q) + b + 3

def digitwise(op, x, y, log):
    X, Y, s, t, n = Digits(x, 1, log), Digits(y, 2, log), mark(x), mark(y), 0
    f = {'and': lambda u, v: u & v, 'or': lambda u, v: u | v, 'xor': lambda u, v: u ^ v}[op]
    row, R = f(s, t), quote(op, x, y).letters['R']
    column = lambda i: f(X[i] ^ s, Y[i] ^ t) ^ row
    for i in range(R - 1, -1, -1):
        n += 1
        if column(i) or i == 0: break
    cells = []
    for j in range(i + 1): cells.append(column(j)); n += 1
    return number(row, cells), n

def shift(op, x, y, log):
    X, Y, s, t, n = Digits(x, 1, log), Digits(y, 2, log), mark(x), mark(y), 0
    q = quote(op, x, y)
    if q.row.endswith('zero') or q.letters['g'] == 1: return (-1 if s else 0), 1
    k = 0
    for i in range(Y.a - 1, -1, -1): k = 2 * k + Y[i]; n += 1
    if t: k += 1; n += 1
    R = q.letters['R']
    if (op == 'shl') != (t == 1): cells = [s] * k + ([] if x == -1 else [X[i] for i in range(X.a)])
    else: cells = [X[i] for i in range(k, X.a)]
    assert len(cells) <= R
    return number(s, cells), n + R                                  # one step for each cell of the room

def carry_out(op, x, y):
    log = []
    if op == 'add': z, n = add_like(x, y, 0, log)
    elif op in ('sub', 'minus'): z, n = add_like(x, y, 1, log, op == 'sub')
    elif op == 'mul': z, n = product(x, y, log)
    elif op == 'divmod': z, n = division(x, y, log); z = ('T', z)
    elif op in ('shl', 'shr'): z, n = shift(op, x, y, log)
    else: z, n = digitwise(op, x, y, log)
    return z, n, log

def check(op, x, y):
    q = quote(op, x, y); z, n, log = carry_out(op, x, y)
    ok = lambda who, i: any(r[0] == who and min(r[1:3]) <= i <= max(r[1:3]) for r in q.size + q.emit)
    wrong = []
    if z != q.result: wrong.append(('result', z, q.result))
    if n != q.letters['g']: wrong.append(('steps', n, q.letters['g']))
    if q.S is not None and q.c not in q.S: wrong.append(('construction outside S', q.c, q.S))
    if q.c > q.letters['R'] and q.row != 'divmod.zero': wrong.append(('construction above R', q.c))
    out = [e for e in log if not ok(*e)]
    if out: wrong.append(('read outside the ranges', out[:3]))
    return wrong

if __name__ == '__main__':
    far = 1 << int(sys.argv[1]) if len(sys.argv) > 1 else 64
    random.seed(154); bad, count = [], {}
    def one(op, x, y):
        w = check(op, x, y); count[op] = count.get(op, 0) + 1
        if w: bad.append((op, x, y, w))
    small = range(-far, far)
    for op in OPS:
        if op == 'compare': continue
        for x in small:
            for y in (range(-9, 10) if op in ('shl', 'shr') else small):
                if op != 'divmod' or y: one(op, x, y)
        if op in ('shl', 'shr'): continue
        for _ in range(300):
            x, y = (random.choice((1, -1)) * random.getrandbits(random.randint(1, 130)) for _ in 'xy')
            if op != 'divmod' or y: one(op, x, y)
    print('pairs of numbers:', count); print('WRONG' if bad else 'all as the price says', len(bad))
    for b in bad[:12]: print(b)
    sys.exit(bool(bad))
