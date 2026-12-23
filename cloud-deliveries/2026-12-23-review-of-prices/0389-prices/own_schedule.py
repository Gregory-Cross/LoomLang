"""Own schedules for and, or, xor, shl, shr, frozen before the proposal 0389 was opened.
Every step is carried out, one digit place at a time, and counted. Usage: own_schedule.py [N] [planted fault]
N: all pairs of numbers of widths 1..N (shift amounts: widths 1..min(N,7))."""
import sys
bits = lambda x: max(1, x.bit_length())
FAULT = ""

def bitwise(op, x, y):
    a, b = bits(x), bits(y); f = {"and": lambda u, v: u & v, "or": lambda u, v: u | v, "xor": lambda u, v: u ^ v}[op]
    lx, ly = [x >> i & 1 for i in range(a)], [y >> i & 1 for i in range(b)]
    d = lambda l, i: l[i] if i < len(l) else 0
    size = emit = fields = 0
    if op == "or" or (op == "xor" and (a != b or a == 1)): c = max(a, b)          # the widths give the width of the result
    else:
        top = min(a, b) if op == "and" else a - 1                                 # equal widths: the two top digits of xor cancel
        i = top - 1
        while True:                                                                # size pass, down to the first 1 or to place 0
            size += 1; fields = max(fields, i, i + 1)
            if f(d(lx, i), d(ly, i)) or i == 0: c = i + 1; break
            i -= 1
    out = []
    for i in range(c): out.append(f(d(lx, i), d(ly, i))); emit += 1; fields = max(fields, i, c)
    return out, c, size, emit, fields

def shift(op, x, y):
    a, b = bits(x), bits(y); lx = [x >> i & 1 for i in range(a)]; size = 0; n = 0; out = []
    if op == "shr" and b > bits(a): return [0], 1, 0, 1, 1                         # the widths show y > a
    for i in reversed(range(b)): n = 2 * n + (y >> i & 1); size += 1
    if op == "shl":
        if a == 1 and x == 0: size += 1; c = 1                                    # zero test: one digit of x
        else: size += a == 1; c = a + n
        if x == 0: out = [0]
        else:
            for _ in range(n): out.append(0)
            for j in range(a): out.append(lx[j])
    else:
        c = max(1, a - n); out = [lx[n + j] for j in range(a - n)] if n < a else [0]
    return out, c, size, len(out), max(n, c, a)

def own(op, a, b):
    """(R, T, steps) from the two widths alone. T is edition 3's four fields of p digits."""
    m, t = max(a, b), min(a, b); p = bits(2 * (a + b + 2))
    if op == "and": return t, 4 * p, t + 1
    if op == "or": return m, 4 * p, m
    if op == "xor": return (m, 4 * p, m) if a != b or a == 1 else (a - 1, 4 * p, a)
    if op == "shl": R = a + 2 ** b - 1; return R, 4 * bits(2 * (R + 2)), b + (a == 1) + R
    if b > bits(a): return 1, 4 * bits(2 * (a + 2)), 1
    R = max(1, a - (0 if b == 1 else 2 ** (b - 1))); return R, 4 * bits(2 * (a + 2)), b + R

def main():
    global FAULT
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 7; FAULT = sys.argv[2] if len(sys.argv) > 2 else ""
    true = {"and": lambda x, y: x & y, "or": lambda x, y: x | y, "xor": lambda x, y: x ^ y, "shl": lambda x, y: x << y, "shr": lambda x, y: x >> y}
    for op in true:
        best, least, n = {}, {}, 0
        for x in range(2 ** N):
            for y in range(2 ** (min(N, 7) if op in ("shl", "shr") else N)):
                out, c, s, e, fld = (bitwise if op in ("and", "or", "xor") else shift)(op, x, y); n += 1
                z = sum(v << i for i, v in enumerate(out)); k = (bits(x), bits(y)); R, T, g = own(op, *k)
                if FAULT == "low": g -= 1
                if FAULT == "R": R -= 1
                assert z == true[op](x, y) and c == bits(z) == len(out), ("result", op, x, y)
                assert c <= R, ("result space too low", op, x, y, c, R)
                assert s + e <= g, ("steps too low", op, x, y, s + e, g)
                assert fld < 2 ** (T // 4), ("field", op, x, y)
                best[k] = max(best.get(k, 0), s + e); least[k] = min(least.get(k, 9**9), s + e)
        exact = all(best[k] == own(op, *k)[2] for k in best); const = sum(best[k] == least[k] for k in best)
        rr = "reached for every pair of widths" if exact else "NOT reached at %s" % [k for k in best if best[k] != own(op, *k)[2]][:5]
        print(f"{op}: {n} pairs of numbers, {len(best)} pairs of widths; result right, steps never above the price; the price is {rr}; same number of steps for all digits at {const} pairs of widths")
main()
