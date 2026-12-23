"""Own check of the proposal 0389 and of the draft. Usage: check_prices.py REPLAY.jsonl GRID.jsonl [planted fault]
The two files are the author's data (LOGS of the delivery, unpacked). No script of the author is run."""
import sys, json
from fractions import Fraction
from collections import Counter
bits = lambda x: max(1, x.bit_length())
FAULT = sys.argv[3] if len(sys.argv) > 3 else ""
OPS = ("and", "or", "xor", "shl", "shr")

def price(which, op, a, b):
    """(alpha, R, T, gamma). draft: table E4-b. exact, simple: the two lists of 0389. keep: its 'compatibility alternative'. one: my proposal."""
    m, t = max(a, b), min(a, b) if op == "and" else max(a, b); q = bits(2 * (a + b + 2))
    if op in ("and", "or", "xor"):
        if which == "draft": r = (a + b, t, 4 * q, 2 * (m + 1))
        elif which == "keep": r = (a + b, t, 4 * q, 2 * (t + 1))
        elif which == "one": r = (a + b, t, 4 * q, t + 1)
        elif which == "simple": r = (2 * t if op == "and" else a + b, t, 4 * bits(2 * (t + 2)), 2 * (t + 1))
        else: r = (2 * t if op == "and" else a + b, max(1, t - 1) if op == "xor" and a == b else t, 4 * bits(t + 1), t + 1)
    elif op == "shl":
        R = a + 2 ** b - 1
        r = (a + b, R, 4 * bits(max(R, b) + 1), b + (a == 1) + R) if which == "exact" else (a + b, R, 4 * bits(2 * (R + 2)), b + 1 + R)
    elif b > bits(a):
        r = {"exact": (0, 1, 0, 1), "simple": (0, 1, 4 * bits(2 * (a + 2)), 1)}.get(which, (a + b, 1, 4 * bits(2 * (a + 2)), 1))
    else:
        L = 0 if b == 1 else 2 ** (b - 1); R = max(1, a - L)
        r = (b + max(0, a - L) if which in ("exact", "simple") else a + b, R, 4 * bits(max(a, b, R) + 1 if which == "exact" else 2 * (a + 2)), b + R)
    if FAULT == "gamma" and which == "exact": r = r[:3] + (r[3] - 1,)
    if FAULT == "alpha" and which == "exact" and op == "shr": r = (max(0, r[0] - 1),) + r[1:]
    if FAULT == "order" and which == "simple" and op == "or": r = (r[0] + 5,) + r[1:]
    return r
W = lambda which, op, a, b: sum(price(which, op, a, b))

def carry_out(op, x, y):
    """The schedule of the text, digit by digit: result, width, steps, different digits read, reads, largest number in a field."""
    a, b = bits(x), bits(y); X, Y = [x >> i & 1 for i in range(a)], [y >> i & 1 for i in range(b)]; seen = Counter(); steps = 0; big = 0; out = []
    def rd(k, i):
        seen[k, i] += 1; return (X if k == 0 else Y)[i]
    if op in ("and", "or", "xor"):
        t = min(a, b) if op == "and" else max(a, b)
        def col(i):
            u = rd(0, i) if i < a else 0; v = rd(1, i) if i < b else 0
            return u & v if op == "and" else u | v if op == "or" else u ^ v
        i = t - 1
        while True:
            steps += 1; big = max(big, i + 1)
            if col(i) or i == 0: break
            i -= 1
        c = i + 1
        for i in range(c): out.append(col(i)); steps += 1
    elif op == "shr" and b > bits(a): c = 1; out = [0]; steps = 1
    else:
        n = 0
        for i in reversed(range(b)): n |= rd(1, i) << i; steps += 1
        nought = False
        if op == "shl" and a == 1: nought = rd(0, 0) == 0; steps += 1
        c = (1 if nought else a + n) if op == "shl" else max(1, a - n); big = max(n, c)
        for i in range(c):
            j = i - n if op == "shl" else i + n
            out.append(rd(0, j) if 0 <= j < a and not nought else 0); steps += 1
    return sum(d << i for i, d in enumerate(out)), c, steps, len(seen), sum(seen.values()), big

truth = {"and": lambda x, y: x & y, "or": lambda x, y: x | y, "xor": lambda x, y: x ^ y, "shl": lambda x, y: x << y, "shr": lambda x, y: x >> y}
LISTS = ("draft", "exact", "simple", "keep", "one")
N, S = 8, 7
for op in OPS:                                       # 1. every number of every small width
    top = {}; count = 0; tight_reads = 0
    for x in range(1 << N):
        for y in range(1 << (S if op == "shl" else N)):
            z, c, st, dist, reads, big = carry_out(op, x, y); a, b = k = bits(x), bits(y); count += 1
            assert z == truth[op](x, y) and c == bits(z)
            for w in LISTS:
                al, R, T, g = price(w, op, a, b)
                assert c <= R and st <= g, ("TOO LOW", w, op, x, y, "width", c, R, "steps", st, g)
                assert dist <= al or (w == "draft" and False), ("TOO LOW", w, op, x, y, "digits", dist, al)
                assert T == 0 and op == "shr" and b > bits(a) or big < 2 ** (T // 4), ("field", w, op, x, y)
                assert reads + c <= al + R + g, ("TOO LOW counted read by read", w, op, x, y)
            o = top.setdefault(k, [0, 0, 0]); o[:] = max(o[0], c), max(o[1], st), max(o[2], dist)
    for k, o in top.items(): al, R, T, g = price("exact", op, *k); assert o == [R, g, al], ("not reached", op, k, o, (R, g, al))
    print(f"1 {op}: {count} pairs, {len(top)} pairs of widths: no list too low; the author's exact R, steps and digits are each reached")
bad = 0                                              # 2. order of the lists
for op in OPS:
    for a in range(1, 401):
        for b in range(1, 41 if op == "shl" else 401):
            d, s, e, k, o = (W(w, op, a, b) for w in ("draft", "simple", "exact", "keep", "one")); assert d >= s >= e and d >= k >= o >= e, ("order", op, a, b)
print("2 draft >= simple >= exact and draft >= keep >= one >= exact for all widths to 400 (amount of shl to 40)")
g = [json.loads(l) for l in open(sys.argv[2])]; n = 0; M = {}   # 3. the author's grid
for r in g[:-1]:
    v = [W(w, r["op"], r["a"], r["b"]) for w in ("draft", "simple", "exact")]; assert v == [r["old"], r["simple"], r["tight"]], r; n += 1
    M[r["op"]] = max(M.get(r["op"], (0,)), (Fraction(v[0], v[2]), r["a"], r["b"]))
print("3 grid:", n, "rows agree; largest draft/exact:", {k: (str(v[0]), v[1:]) for k, v in M.items()})
tot = {}; none = Counter()                           # 4. the six programs: only their bitwise and shift events
def events(task, n, v):
    if task == 0: return [(o, v[0], v[1]) for o in ("and", "or", "xor")]
    if task == 1: return [("and", *v)]
    if task == 4: z = v[0] | v[1] << n; return [("shl", v[1], n), ("or", v[0], v[1] << n), ("and", z, (1 << n) - 1), ("shr", z, n)]
    if task == 5: return [("shl", *v), ("shr", v[0] << v[1], v[1])]
    out = []; e = v[0]
    if task == 2:
        for _ in range(n):
            for j in range(n):
                new = v[j + 1] if e >> j & 1 else 0; out += [("and", e, 1 << j), ("or", e, new)]; e |= new
        return out
    for j in range(2, n + 1):
        mask = sum(1 << k for k in range(j * j, n + 1, j)); out.append(("and", e, 1 << j))
        if not e >> j & 1: out.append(("or", e, mask)); e |= mask
    f = (1 << n + 1) - 1; return out + [("xor", e, f), ("and", e ^ f, f ^ 3)]
for l in open(sys.argv[1]):
    r = json.loads(l); F = r["full"]; ev = events(r["task"], r["n"], r["v"])
    sums = {w: sum(W(w, o, bits(x), bits(y)) for o, x, y in ev) for w in LISTS}; assert Counter(o for o, _, _ in ev) == Counter({k: c for k, c in F["old"]["rows"].items() if k in OPS})
    assert F["old"]["W"] - F["simple"]["W"] == sums["draft"] - sums["simple"] and F["old"]["W"] - F["tight"]["W"] == sums["draft"] - sums["exact"], r["i"]
    t = tot.setdefault(r["task"], Counter())
    for w in LISTS: t[w] += F["old"]["W"] - sums["draft"] + sums[w]
print("4 the savings of all 2040 runs agree. Work by list:")
for t, c in tot.items(): print("  task", t, dict(c))
s = sum(tot.values(), Counter()); print("  all", dict(s), {w: f"-{100 - 100 * s[w] / s['draft']:.2f}%" for w in LISTS})
wrong = lambda a, b: a + b + 1                       # 5. an operation that does its work, cheaper than the same operation refused for a wrong kind
for w in LISTS:
    inv = [(a + b, op, a, b, W(w, op, a, b)) for op in OPS for a in range(1, 41) for b in range(1, 8 if op == "shl" else 41) if W(w, op, a, b) < min(wrong(a, 1), wrong(1, b)) or W(w, op, a, b) < wrong(1, b)]
    print("5", w, "costs less with two numbers than with a tuple in place of one of them:", len(inv), "pairs of widths, smallest", min(inv)[1:] if inv else None)
E3cmp = lambda a, b: a + b + 3 + 4 * bits(2 * (a + b + 2)) + (1 + 2 * a if a == b else 1)
for b in (2, 16, 64, 1024): print("6 is y zero? width of y", b, ": compare(y,0)", E3cmp(b, 1), "; shr(1,y) then compare with 0:", {w: W(w, "shr", 1, b) + E3cmp(1, 1) + 1 for w in LISTS})
print("7 examples:", {(o, a, b): {w: W(w, o, a, b) for w in LISTS} for o, a, b in [("and", 1024, 1), ("and", 1024, 1024), ("or", 1024, 1024), ("xor", 8, 8), ("shr", 1024, 4), ("shr", 1024, 1024), ("shl", 64, 4), ("and", 1024, 512)]})
