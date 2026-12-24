"""Every number and example of the three pages, worked out anew from table E4-b as I read it.   numbers.py E4-FOLDER EVALUATOR
Nothing is taken from the evaluator but for the two example records and the sweep at the end. Exit 1 at the first difference."""
import itertools, json, re, subprocess, sys
from pathlib import Path
E4 = Path(sys.argv[1]); page = (E4 / "EDITION.md").read_text(encoding="utf-8"); div = (E4 / "DIVISION-PRICE.md").read_text(encoding="utf-8")
bits = lambda n: max(1, n.bit_length()); done = []
def ok(what, a, b): assert a == b, (what, a, b); done.append(what)
def price(op, x, y):                         # row, w, c, parts
    a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2)); u, l = 2**b - 1, 0 if b == 1 else 2**(b - 1)
    if op == "mul": row, R, T, g, c = "mul", a + b, a + b + 8 * p, a * b + 2 * (a + b), bits(x * y)
    elif op == "divmod" and y == 0: row, R, T, g, c = "divmod.zero", 3, 0, 1, 3
    elif op == "divmod" and a < b: row, R, T, g, c = "divmod.short", a + 4, 8 * p, a + 4, a + 4
    elif op == "divmod":
        B, K, R = b + 1, a - b + 1, a + 4; row, T, g, c = "divmod.funded", B + K + 8 * p, B + K * (B + 1) + b + R, 3 + bits(x // y) + bits(x % y)
    elif op == "shl": 
        if x == 0: row, R, g, c = "shl.zero", 1, 1, 1
        else: row, R, c = "shl", a + u, a + y; g = b + R
        p = bits(2 * (R + 2)); T = 4 * p
    elif op == "shr":
        p = bits(2 * (a + 2)); T = 4 * p
        if b <= bits(a): row, R, c = "shr", max(1, a - l), max(1, a - y); g = b + R
        else: row, R, g, c = "shr far", 1, 1, 1
    else:
        v = {"and": x & y, "or": x | y, "xor": x ^ y}[op]; row, R, T, c = op, min(a, b) if op == "and" else m, 4 * p, bits(v); g = R + 1
    return row, a + b + R + T + g, c, dict(a=a, b=b, p=p, R=R, T=T, gamma=g)
def S(op, a, b):
    m = max(a, b); u, l = 2**b - 1, 0 if b == 1 else 2**(b - 1)
    if op == "add": return {a + 1} if a == b >= 2 else {m, m + 1}
    if op == "sub": return {1} if a < b else set(range(1, max(1, a - 1) + 1)) if a == b else set(range(1, a + 1)) if a == b + 1 else {a - 1, a}
    if op == "mul": return {1, m} if min(a, b) == 1 else {a + b - 1, a + b}
    if op == "divmod": return {a + 4} if b == 1 else set(range(max(5, a - b + 4), a + 5))
    if op == "shl": return set(range(a + l, a + u + 1))
    if op == "shr": return {1} if b > bits(a) else set(range(max(1, a - u), max(1, a - l) + 1))
    if op == "and": return {a} if a == b else set(range(1, min(a, b) + 1))
    if op == "or": return {m}
    return {m} if a != b else set(range(1, max(1, a - 1) + 1))
# the prices that the page names
for text, op, x, y in (("2·2 costs [56,3]", "mul", 2, 2), ("3·3 costs [56,4]", "mul", 3, 3), ("12·5 costs [87,6]", "mul", 12, 5), ("1 ÷ 2 costs [45,5]", "divmod", 1, 2), ("13 `and` 6, which is 4, costs [34,3]", "and", 13, 6)):
    assert text in page, text; ok(text, [*price(op, x, y)[1:3]], json.loads(re.search(r"\[[\d,]+\]", text)[0])); 
ok("13 and 6", 13 & 6, 4)
# WORDS.md is no rule; its prices all the same
for op, x, y, due in (("mul", 6, 7, [79, 6]), ("divmod", 17, 5, [95, 7]), ("divmod", 7, 0, [8, 3]), ("divmod", 2, 9, [58, 6]), ("shl", 5, 3, [39, 6]), ("shr", 40, 3, [38, 3]), ("shl", 0, 1000, [25, 1]), ("xor", 12, 5, [36, 4])): ok("WORDS " + op, [*price(op, x, y)[1:3]], due)
# E4-b, INFERENCE: steps of a product against two passes of ab+R steps
for a, b in itertools.product(range(1, 40), repeat=2):
    now = a + b + a * b + 2 * (a + b); then = 2 * (a * b + a + b); d = now - then     # 8p stands in both, R of kept digits only now
    ok("product against two passes", (d == 1) if min(a, b) == 1 else (d == 0) if a == b == 2 else d < 0, True)
# every number of S occurs, and nothing else; the one exception
f = dict(add=lambda x, y: bits(x + y), sub=lambda x, y: bits(max(x - y, 0)), mul=lambda x, y: bits(x * y), divmod=lambda x, y: 3 + bits(x // y) + bits(x % y), shr=lambda x, y: bits(x >> y), shl=lambda x, y: bits(x << y),
         **{"and": lambda x, y: bits(x & y), "or": lambda x, y: bits(x | y), "xor": lambda x, y: bits(x ^ y)})
gone = []; of = lambda w: [0, 1] if w == 1 else range(2**(w - 1), 2**w)
for op in f:
    for a, b in itertools.product(range(1, 7), repeat=2):
        if op == "divmod" and a < b: continue
        seen = {f[op](x, y) for x in of(a) for y in of(b) if not (op == "divmod" and y == 0) and not (op == "shl" and x == 0)}; want = S(op, a, b)
        assert seen <= want, (op, a, b, seen, want); gone += [(op, a, b, *sorted(want - seen))] if want - seen else []
ok("each number of S occurs, but one", gone, [("divmod", 3, 2, 7)])
# R never less than c; w from the headers alone; γ >= 1
for op in ("mul", "divmod", "shl", "shr", "and", "or", "xor"):
    by = {}
    for x, y in itertools.product(range(70), repeat=2):
        row, w, c, q = price(op, x, y); assert c <= q["R"]; key = (q["a"], q["b"], op == "divmod" and y == 0, op == "shl" and x == 0); assert by.setdefault(key, w) == w
ok("R >= c, and w by the headers", 1, 1)
# DIVISION: closed forms, the schedule carried out, buffer, sums
for n in range(0, 260):
    for d in range(1, 70):
        a, b = bits(n), bits(d); row, w, c, q = price("divmod", n, d); p = q["p"]
        if a < b: assert w == a + b + 2 * (a + 4) + 8 * p and c == a + 4; continue
        B, K = b + 1, a - b + 1; N = K * B + 2 * K + 3 * B + 1; assert q["gamma"] == N and w == 3 * a + b + 6 + 8 * p + N
        steps = 0; buf = [0] * B
        for i in range(B - 1, -1, -1): buf[i] = (n >> (i + K)) & 1 if i <= b - 2 else 0; steps += 1
        val = lambda: sum(v << i for i, v in enumerate(buf)); signed = lambda: val() - (buf[-1] << B); assert -d <= signed() < d
        store = [0] * K; noted = 0
        for k in range(K - 1, -1, -1):
            minus = buf[-1] == 0; carry = int(minus); kept = (n >> k) & 1
            for i in range(B):
                s = kept + (((d >> i) & 1) ^ int(minus)) + carry; kept, buf[i], carry = buf[i], s & 1, s >> 1; steps += 1
            assert -d <= signed() < d; store[k] = 1 - buf[-1]; steps += 1
            if not noted and (store[k] or k == 0): noted = k + 1
        neg = buf[-1]; carry = 0; wr = 0
        for i in range(b):
            if neg: s = buf[i] + ((d >> i) & 1) + carry; buf[i], carry = s & 1, s >> 1
            steps += 1
            if buf[i] or i == 0: wr = i + 1
        Q = sum(v << i for i, v in enumerate(store)); r = sum(v << i for i, v in enumerate(buf[:b])); assert (Q, r, noted, wr) == (n // d, n % d, bits(n // d), bits(n % d)), (n, d)
        steps += K + b + 3; assert steps == N
ok("DIVISION, section 1 carried out", 1, 1)
assert "a = 1, b = 2, p = bits(10) = 4, R = 5, T = 32 and γ = 5, so w = 1+2+5+32+5 = 45 and c = 5" in div; ok("smallest short division", price("divmod", 1, 2), ("divmod.short", 45, 5, dict(a=1, b=2, p=4, R=5, T=32, gamma=5)))
# E4-i
ok("13 by 3", price("divmod", 13, 3), ("divmod.funded", 85, 7, dict(a=4, b=2, p=5, R=8, T=46, gamma=25)))
blocks = re.findall(r"~~~json\n(.*?)\n~~~", page, re.S); start, line, frag = blocks
def ev(doc, o="ordinary"): b = doc.encode(); r = subprocess.run([sys.argv[2], "B/s", o, "program-stdin", str(len(b))], input=b, capture_output=True); return r.returncode, r.stdout.decode().splitlines()
code, rows = ev(start); ok("the example has 5 lines", (code, len(rows)), (0, 5)); ok("the example's line", rows[3], line)
d = json.loads(start); d["pool"] = dict(x=1, y=9); d["program"]["definitions"]["d"]["sites"]["n"][1] = "shl"; d["grant"] = dict(W=6, C=1); code, rows = ev(json.dumps(d, separators=(",", ":")))
ok("the certified example", re.search(r'"fragments":(\[.*\]),"held_account"', rows[3])[1], frag)
for W, cert in ((1, True), (2, False)): d["pool"] = dict(x=1, y=4); d["grant"] = dict(W=W + 3, C=1); code, rows = ev(json.dumps(d)); ok("1 shifted by 4 at W = %d" % W, ("work_certificate" in rows[3], json.loads(rows[3])["phase"]), (cert, "WorkCheck"))
ok("`011` is 6", int("011"[::-1], 2), 6)
sha = __import__("hashlib").sha256; root = E4.parents[3]
for path, h in re.findall(r"\| \[`([^`]+)`\]\([^)]*\) \| `([0-9a-f]{64})`", page):
    if "PROGRAM-INPUT" in path: raw = subprocess.run(["git", "-C", str(root), "show", "c1f40aeb40467b6e77f950908966bce31647fa67"], capture_output=True).stdout
    else: raw = (root / path).read_bytes()
    ok("digest " + path, sha(raw).hexdigest(), h)
rows4 = json.loads((E4 / "descriptor.json").read_text()); print(len(set(done)), "statements,", len(done), "comparisons, all as the page says")
