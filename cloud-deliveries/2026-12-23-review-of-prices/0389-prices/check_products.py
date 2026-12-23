"""Do mul and divmod of the draft follow the principle of the other rows? Every step carried out and counted. Usage: check_products.py [planted fault]"""
import sys
bits = lambda x: max(1, x.bit_length()); FAULT = sys.argv[1] if len(sys.argv) > 1 else ""; N = 7
def mul(x, y):
    """Column by column: one step for each product of two digits, one for each column. Size pass over all a+b columns, emission of c columns."""
    a, b = bits(x), bits(y)
    def sweep(top):
        n = carry = high = 0; out = []
        for k in range(top):
            s = carry
            for i in range(max(0, k - b + 1), min(a, k + 1)): s += (x >> i & 1) & (y >> k - i & 1); n += 1
            n += 1; out.append(s & 1); carry = s >> 1; high = k + 1 if s & 1 else high
        return n, max(1, high), out, carry
    n1, c, _, rest = sweep(a + b); assert rest == 0
    n2, _, out, _ = sweep(c); return sum(d << i for i, d in enumerate(out)), c, n1 + n2
def short(x, y): return (0, x), bits(x) + 4, bits(x) + 1 + 3                     # copy the remainder, write the digit 0, head and two slots
def funded(x, d):
    """Schedule of DIVISION-PRICE: reserved actions and carried out actions."""
    a, b = bits(x), bits(d); B, K = b + 1, a - b + 1; res = done = 0; w = None
    for sweep in (1, 2):
        s = x >> K; res += B; done += B; q = 0; cq = None
        for k in reversed(range(K)):
            s = 2 * s + (x >> k & 1); assert s < 2 ** B; res += 2 * B; done += 2 * B
            res += B; u = s >= d
            if u: s -= d; done += B
            q = 2 * q + u; res += 1; done += 1
        res += b; done += b; r = s
    res += 3; done += 3; return (q, r), 3 + bits(q) + bits(r), res, done
G = {"mul": lambda a, b: 2 * (a * b + a + b), "short": lambda a, b: 2 * (a + 4),
     "funded": lambda a, b: 2 * (b + 1) + 2 * (a - b + 1) * (3 * b + 4) + 2 * b + 3}
if FAULT == "gamma": G = {k: (lambda f: lambda a, b: f(a, b) - 1)(f) for k, f in G.items()}
if FAULT == "half": G["short"] = lambda a, b: a + 3
top = {}; n = 0
for x in range(1 << N):
    for y in range(1 << N):
        a, b = bits(x), bits(y); z, c, st = mul(x, y); n += 1; assert z == x * y and c == bits(z) <= a + b
        assert st <= G["mul"](a, b), ("too low", "mul", x, y, st); top["mul", a, b] = max(top.get(("mul", a, b), 0), st)
        if y == 0: continue
        if a < b: z, c, done = short(x, y); row = "short"
        else: z, c, res, done = funded(x, y); row = "funded"; assert res == G["funded"](a, b), ("reserved", x, y, res)
        assert z == divmod(x, y) and c == 3 + bits(z[0]) + bits(z[1]) and c <= a + 4 and done <= G[row](a, b), ("too low", row, x, y, done)
        top[row, a, b] = max(top.get((row, a, b), 0), done)
print(n, "pairs of numbers: results right, no price too low")
for row in ("mul", "funded", "short"):
    slack = {k[1:]: G[row](*k[1:]) - v for k, v in top.items() if k[0] == row}
    if row == "mul": print("mul: steps paid beyond the largest need: a,b >= 2:", {v for k, v in slack.items() if min(k) > 1}, "; one width 1:", {v for k, v in slack.items() if min(k) == 1})
    else: print(row, ": steps paid beyond the largest need:", sorted(set(slack.values())), "smallest pair of widths", min(slack), "paid", G[row](*min(slack)), "needed", top[(row,) + min(slack)])
p = lambda a, b: bits(2 * (a + b + 2))
w = {"mul": lambda a, b: 2 * (a + b) + 8 * p(a, b) + G["mul"](a, b), "short": lambda a, b: a + b + a + 4 + 8 * p(a, b) + G["short"](a, b), "funded": lambda a, b: a + b + a + 4 + b + 1 + 8 * p(a, b) + G["funded"](a, b), "zero": lambda a, b: a + b + 4}
print("short, w now and with one pass:", {(a, b): (w["short"](a, b), w["short"](a, b) - a - 4) for a, b in [(1, 2), (8, 16), (64, 65), (1024, 1025)]})
valid = {"mul": lambda a, b: True, "short": lambda a, b: a < b, "funded": lambda a, b: a >= b, "zero": lambda a, b: b == 1}
low = [(r, a, b) for r in w for a in range(1, 65) for b in range(1, 65) if valid[r](a, b) and w[r](a, b) < a + b + 1]
print("cheaper than the wrong kind of the same widths:", len(low))
shr = lambda a, b: (a + b + 1 + 4 * bits(2 * (a + 2)) + 1) if b > bits(a) else a + b + 2 * max(1, a - (0 if b == 1 else 2 ** (b - 1))) + 4 * bits(2 * (a + 2)) + b
print("x / 2^n by shr and by divmod, x of 64 digits:", {k: (shr(64, bits(k)), w["funded"](64, k + 1)) for k in (1, 8, 32)})
