"""The seven operations for own.py, from E4-b and E4-c of their text alone. A division by y > 0 forms quotient, remainder, tuple in this
order, each with its own cost; the zero of a division by zero stands and costs nothing. importing this module adds them."""
import own
from own import width as B, two, Val, OPS
ZERO = Val("n", 0)
def _p(a, b): return B(2 * (a + b + 2))
def row(a, b, R, T, g): return a + b + R + T + g
def plain(f):
    def g(x, y, new):
        w, r, sp = f(x, y, B(x), B(y)); c = B(r); return w, c, lambda: new("n", r, (), c), sp
    return g
def mul(x, y, a, b): R = a + b; return row(a, b, R, 8 * _p(a, b), 2 * (a * b + R)), x * y, True
def shr(x, y, a, b):
    L = 0 if b == 1 else 2 ** (b - 1); p = B(2 * (a + 2))
    if b > B(a): return row(a, b, 1, 4 * p, 1), 0, "far"
    R = max(1, a - L); return row(a, b, R, 4 * p, b + R), x >> y, True
def shl(x, y, new):
    a, b = B(x), B(y)
    if b > 40: return 10 ** 30, 0, None, True                     # certified stop: far above any grant used here
    R = a + 2 ** b - 1; c = 1 if x == 0 else a + y
    return row(a, b, R, 4 * B(2 * (R + 2)), b + 1 + R), c, lambda: new("n", x << y, (), c), True
def bit(f, small):
    def g(x, y, a, b): m = max(a, b); return row(a, b, min(a, b) if small else m, 4 * _p(a, b), 2 * (m + 1)), f(x, y), True
    return g
def divmod_(x, y, new):
    a, b = B(x), B(y)
    if y == 0: return row(a, b, 3, 0, 1), 3, lambda: new("t", None, (ZERO, new.left), 3), False
    q, r = divmod(x, y); c = 3 + B(q) + B(r)
    def make(): n = new("n", q, (), B(q)); k = new("n", r, (), B(r)); return new("t", None, (n, k), 3)
    if a < b: return row(a, b, a + 4, 8 * _p(a, b), 2 * (a + 4)), c, make, False
    D, K = b + 1, a - b + 1
    return row(a, b, a + 4, b + 1 + 8 * _p(a, b), 2 * D + 2 * K * (3 * D + 1) + 2 * b + 3), c, make, True
def op(f):
    base = two(f)
    def g(a, b, new):
        class New:                                                # a maker that remembers the dividend as a value
            left = a
            def __call__(s, *z): return new(*z)
        return base(a, b, New())
    return g
OPS.update({"mul": op(plain(mul)), "shr": op(plain(shr)), "shl": op(shl), "divmod": op(divmod_), "and": op(plain(bit(lambda x, y: x & y, True))),
            "or": op(plain(bit(lambda x, y: x | y, False))), "xor": op(plain(bit(lambda x, y: x ^ y, False)))})
