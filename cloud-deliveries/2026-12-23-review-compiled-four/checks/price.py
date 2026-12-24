"""Prices of the seven, written by the reviewer from tables E4-b and DIVISION alone, with shl.zero as `last/3-shift-zero` has it."""
import os
OLD = bool(os.environ.get("OLD_SHL"))
OPS = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
def bits(n): return n.bit_length() or 1
def price(op, x, y):
    """(row, w, c). x, y naturals. For shl w and c are numbers; the result is not formed."""
    a, b = bits(x), bits(y); m, n = max(a, b), min(a, b); p = bits(2 * (a + b + 2))
    if op == "mul": R = a + b; return "mul.natural", a + b + R + R + 8 * p + a * b + 2 * R, bits(x * y)
    if op == "divmod":
        if y == 0: return "divmod.zero", a + b + 3 + 1, 3
        if a < b: return "divmod.short", a + b + (a + 4) + 8 * p + (a + 4), a + 4
        B, K, R = b + 1, a - b + 1, a + 4
        return "divmod.funded", a + b + R + B + K + 8 * p + B + K * (B + 1) + b + R, 3 + bits(x // y) + bits(x % y)
    u, l = 2 ** b - 1, 0 if b == 1 else 2 ** (b - 1)
    if op == "shl":
        if OLD: R = a + u; return "shl.natural", a + b + R + 4 * bits(2 * (R + 2)) + b + 1 + R, a + y if x else 1   # before last/3-shift-zero
        if x == 0: return "shl.zero", a + b + 1 + 4 * bits(2 * 3) + 1, 1
        R = a + u; return "shl.natural", a + b + R + 4 * bits(2 * (R + 2)) + b + R, a + y
    if op == "shr":
        q = 4 * bits(2 * (a + 2))
        if b > bits(a): return "shr.far", a + b + 1 + q + 1, 1
        R = max(1, a - l); return "shr.natural", a + b + R + q + b + R, max(1, a - y)
    R = n if op == "and" else m
    return op + ".natural", a + b + R + 4 * p + R + 1, bits({"and": x & y, "or": x | y, "xor": x ^ y}[op])
