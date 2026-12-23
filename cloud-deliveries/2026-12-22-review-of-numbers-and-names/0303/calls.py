"""Random calls of all nine functions: reference evaluator against the shape model (value), the own evaluator (value, W, C, events) and, on proper
integers, the REPORT's formulas (W, C). Run: python3 -B calls.py REF PROGRAM.json COUNT SEED [plant]
plant: model | formula | program-mixed | program-range  (each must make rows differ)"""
import copy, json, random, sys
from collections import Counter
import lib
from lib import *
REF, prog, COUNT, SEED = sys.argv[1], json.load(open(sys.argv[2])), int(sys.argv[3]), int(sys.argv[4]); plant = (sys.argv[5:] + [""])[0]
G = random.Random(SEED); ev = Eval(prog); run = prog; mdl = model
if plant == "model": mdl = lambda op, a: NONE if op == "mul" and a[0] == P(0) and not proper(a[1]) else model(op, a)
if plant == "formula": lib.packneg = lambda x, f=lib.packneg: plus(f(x), R(1)) if x == 1 else f(x)
if plant.startswith("program"):
    run = copy.deepcopy(prog); D = run["program"]["definitions"]
    if plant == "program-mixed": D["mixed"]["sites"]["s8"][2] = 0                    # x = y gives zrow.0(0) in place of zrow.1(0)
    else: s = D["check"]["sites"]["s215"]; s[2] = s[2][::-1]                          # rule 12: |b| < r in place of r < |b|
def integer(kind):
    if kind == 0: return G.randint(-6, 6)
    if kind == 1: return G.choice([-1, 1]) * G.getrandbits(G.randint(1, 24))
    return G.choice([-1, 1]) * G.getrandbits(G.randint(25, 140))
def bad(deep=0):
    k = G.randrange(9)
    if k == 0: return E
    if k == 1: return NONE
    if k == 2: return T(*[G.randint(0, 9) for _ in range(G.randint(1, 3))])
    if k == 3: return ("c", "option", 1, G.randint(0, 99))
    if k == 4: return ("c", G.choice(["truth", "order"]), G.randint(0, 1), E)
    if k == 5: return Z(integer(G.randrange(2)))                                         # an integer inside an integer
    if k == 6: return ("c", "zcmd", G.randrange(9), G.randint(0, 9))
    return ("c", "zrow", G.randrange(2), bad()) if deep < 2 else E
def wrong(): k = G.randrange(5); return G.randint(0, 40) if k == 0 else ("c", "zrow", G.randrange(2), bad()) if k < 4 else (lambda v: T(v) if isz(v) else v)(bad())
def claim(kind):
    a = integer(kind); b = integer(G.randrange(kind + 1))
    if G.random() < .15: b = 0
    if kind == 2 and b and abs(a // b) >> 48: a = b * integer(1) + G.randrange(abs(b))   # keeps the ladder and the record short
    q, r = (0, a) if b == 0 else ((a - a % abs(b)) // b, a % abs(b))
    return a, b, q, r
st, diff, n, seen = Counter(), [], 0, set()
while n < COUNT:
    op = G.choice(OPS); kind = G.choice([0, 0, 1, 1, 2]); share = G.random() < .45
    if op == "fromnat": a = [wrong() if share else abs(integer(kind))]
    elif op in ("neg", "size"): a = [Z(integer(kind))]
    elif op == "check":
        a, b, q, r = claim(kind); m = G.randrange(6)
        if m == 1: q += G.choice([-1, 1])
        if m == 2: r += G.choice([-1, 1, abs(b), -abs(b)])
        if m == 3: s = G.choice([-1, 1]); q, r = q - s, r + s * b                          # equation right, range wrong
        if m == 4: q = -q
        a = [Z(a), Z(b), Z(q), Z(r)]
    else: a, b, _, _ = claim(kind); a = [Z(a), Z(b)]
    if op in ("mul",) and kind == 2: a = [Z(integer(2) >> 60 if not share else integer(1)), Z(integer(1))]
    if share and op != "fromnat":
        for i in ([G.randrange(len(a))] if G.random() < .6 else range(len(a))): a[i] = wrong()
    key = (op, tuple(a))
    if key in seen and op not in ("fromnat", "neg", "size", "cmp"): continue
    seen.add(key); n += 1
    ok = nat(a[0]) if op == "fromnat" else all(map(proper, a))
    r = reference(REF, document(run, call(op, a))); x = ev.run(call(op, a)); v = mdl(op, a)
    why = [w for w, c in (("value", r[0] != text(v)), ("own evaluator", r != (text(x[0]),) + x[1:]), ("formula", ok and formula(op, a) != tuple(r[1:3]))) if c]
    ints = lambda v: proper(v) or (not nat(v) and v[0] == "t" and all(map(proper, v[1])))
    out = "right answer" if ok else "none" if v == NONE else "natural 0" if v == 0 else "ACCEPTED" if op == "check" else "proper integer(s)" if ints(v) else "order" if op == "cmp" else \
        "natural" if nat(v) else "zrow case or pair with a wrong inside" if isz(v) or v[0] == "t" else "other value"
    if ok and op == "check": out = "accepted" if v else "refused"
    st[(op, "proper" if ok else "wrong", out)] += 1; st["different", bool(why)] += 1
    if why: diff.append((op, " ".join(map(text, a)), r if isinstance(r, str) else r[:1], text(v)[:80], why))
print("plant:", plant or "none", "| calls", n, "| distinct", len(seen), "| seed", SEED, "| proper", sum(c for k, c in st.items() if k[1] == "proper"), "| wrong shapes", sum(c for k, c in st.items() if k[1] == "wrong"))
for k, c in sorted((k, c) for k, c in st.items() if k[0] != "different"): print(" ", *k, c)
print("calls that differ:", len(diff), Counter(w for d in diff for w in d[4])); [print("   ", str(d)[:400]) for d in diff[:4]]
