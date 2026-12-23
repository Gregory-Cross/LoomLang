"""Does the program accept a malformed or wrong input? Systematic changes of accepted inputs, run on the reference evaluator, against my own strict reading.
usage: python3 -B accept.py EVALUATOR PACKET_FOLDER PART   (PART: single, double, numbers, panel, huge, plants)"""
import json, random, re, sys, time
from collections import Counter
from pathlib import Path
from ev import make, encode, run, nat, sg, COUNT, NONE, TRUE, FALSE
exe, P, part = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
base = json.loads((P / "START-SOLUTION.json").read_text())
MORE = [["signed", 2], ["certificate", 2], ["mine", 2], ["big", 5]]; CNT = dict(COUNT, mine=2, big=5)
def strict(v):
    """My reading of section 2 of the report: None if malformed, else (A, b, n, certificate)."""
    def num(x):
        if not (isinstance(x, tuple) and x[0] == "signed" and nat(x[2]) and (x[1] == 0 or x[1] == 1 and x[2] > 0)): raise ValueError
        return -x[2] if x[1] else x[2]
    def vec(x, n):
        if not (isinstance(x, list) and len(x) == n): raise ValueError
        return [num(t) for t in x]
    try:
        if not (isinstance(v, list) and len(v) == 5): return None
        m, n, A, b, c = v
        if not (nat(m) and nat(n) and isinstance(A, list) and len(A) == m): return None
        A = [vec(r, n) for r in A]; b = vec(b, m)
        if not (isinstance(c, tuple) and c[0] == "certificate"): return None
        if c[1] == 0:
            if not (isinstance(c[2], list) and len(c[2]) == 2 and nat(c[2][0]) and c[2][0] > 0): return None
            return A, b, n, ("solution", c[2][0], vec(c[2][1], n))
        return A, b, n, ("row", vec(c[2], m))
    except ValueError: return None
def truth(v):
    s = strict(v)
    if s is None: return None
    A, b, n, c = s
    if c[0] == "solution": return all(sum(x * z for x, z in zip(r, c[2])) == c[1] * t for r, t in zip(A, b))
    return all(sum(y * r[j] for y, r in zip(c[1], A)) == 0 for j in range(n)) and sum(y * t for y, t in zip(c[1], b)) != 0
PAIR = re.compile(rb'"committed_pair":\[(\d+),(\d+)\]')
def go(v, b=base):
    code, out, err = run(exe, make(b, v, counts=CNT, declarations=MORE))
    if code: return "exit %d" % code, None
    q = json.loads(out[out.rfind(b"\n", 0, len(out) - 1) + 1:])
    if q["kind"] == "pre-entry": return "pre-entry " + q["report"]["cause"], None
    m = PAIR.findall(out[out.rfind(b'"committed_pair"'):]); r = q["projection"]
    return r.get("result") or "stop " + r["stop"]["axis"], tuple(map(int, m[0])) if m else None
LIB = [0, 1, 2, 3, 7, [], [0], [1], [[]], [sg(0)], [sg(1)], [sg(-1)], [sg(0), sg(0)], [1, []], [1, [sg(1)]], [2, [sg(1)]], [0, []], NONE, TRUE, FALSE,
       ("option", 1, 1), ("order", 1, []), ("order", 2, 1), sg(0), sg(1), sg(-1), sg(2), ("signed", 1, 0), ("signed", 0, []), ("signed", 0, sg(1)), ("signed", 1, [1]),
       ("mine", 0, 1), ("mine", 1, 1), ("mine", 0, [1, []]), ("big", 4, 1), ("certificate", 0, []), ("certificate", 1, []), ("certificate", 0, [1, []]), ("certificate", 0, [0, []]), ("certificate", 1, [sg(1)])]
def changes(v):
    """Every subterm replaced by every library value; fields added, dropped, doubled, swapped; case name and number changed."""
    for x in LIB: yield x
    if isinstance(v, list):
        for x in LIB: yield v + [x]; yield [x] + v
        for i in range(len(v)):
            yield v[:i] + v[i + 1:]; yield v[:i] + [v[i], v[i]] + v[i + 1:]
            if i: yield v[:i - 1] + [v[i], v[i - 1]] + v[i + 1:]
            for x in changes(v[i]): yield v[:i] + [x] + v[i + 1:]
    elif isinstance(v, tuple):
        for n, k in CNT.items():
            for j in range(k): yield (n, j, v[2])
        yield (v[0], v[1], [v[2]]); yield (v[0], v[1], v)
        for x in changes(v[2]): yield (v[0], v[1], x)
    elif nat(v): yield v + 1; yield [v]; yield sg(v); yield 2 ** 70 + v
E = encode
STARTS = [E([], [], 0, ("solution", 1, [])), E([], [], 1, ("solution", 1, [0])), E([[]], [0], 0, ("solution", 1, [])), E([[]], [1], 0, ("row", [1])),
          E([[2]], [1], 1, ("solution", 2, [1])), E([[0]], [1], 1, ("row", [1])), E([[1], [1]], [0, 1], 1, ("row", [1, -1])), E([[1, -1]], [2], 2, ("solution", 1, [0, -2]))]
def compare(values, b=base, limit=95):
    t0 = time.time(); seen = set(); tally = Counter(); bad = []; ok = []
    for v in values:
        k = repr(v)
        if k in seen: continue
        seen.add(k)
        if time.time() - t0 > limit: tally["CAPPED by time"] += 1; break
        want = truth(v); got, _ = go(v, b)
        tally["malformed" if want is None else "true" if want else "false", got] += 1
        if (got == "truth.1(⟨⟩)") != (want is True): bad.append(v)
        elif want: ok.append(v)
    return tally, bad, ok
def report(name, values, b=base, limit=95):
    t, bad, ok = compare(values, b, limit); print(name, sum(t.values()), {str(k): n for k, n in sorted(t.items(), key=str)}); bad.sort(key=lambda v: len(repr(v)))
    print("   disagreements", len(bad), "shortest", bad[:2]); return ok
if part == "single":
    lim = 80
    for s in STARTS: report("single changes of %s" % s, changes(s), limit=lim)
if part == "double":
    s = STARTS[0]; rng = random.Random(270); ALL = [w for v in changes(s) for w in changes(v) if isinstance(w, list) and len(w) == 5]
    uniq = list({repr(v): v for v in ALL}.values()); rng.shuffle(uniq); print("double changes of the empty system with 5 fields:", len(uniq))
    report("double, random order", uniq, limit=100)
if part == "numbers":
    R = range(-2, 3); V = [E([[a]], [b], 1, ("solution", d, [z])) for a in R for b in R for d in range(3) for z in R] + [E([[a]], [b], 1, ("row", [y])) for a in R for b in R for y in R]
    report("all 1x1 with entries -2..2, d 0..2", V)
    rng = random.Random(271); V = []
    while len(V) < 1500:
        m, n = rng.choice([(1, 2), (2, 1), (2, 2), (0, 2), (2, 0), (3, 1)]); A = [[rng.randint(-1, 1) for _ in range(n)] for _ in range(m)]; b = [rng.randint(-1, 1) for _ in range(m)]
        V.append(E(A, b, n, ("solution", rng.randint(1, 2), [rng.randint(-1, 1) for _ in range(n)]) if rng.random() < .5 else ("row", [rng.randint(-1, 1) for _ in range(m)])))
    report("random small systems with random certificates", V)
if part == "panel":
    rng = random.Random(272); V = []
    rec = [json.loads(l) for f in sorted(P.glob("SYSTEMS-*.jsonl")) for l in f.read_text().splitlines()]
    big = sorted(range(606), key=lambda i: -rec[i]["price"][0])[:20]
    for i in big + list(range(0, 600, 6)):
        r = rec[i]; A = [list(x) for x in r["A"]]; b = list(r["b"]); c = r["certificate"]; c = ("solution", c[1], list(c[2])) if c[0] == "solution" else ("row", list(c[1]))
        for w in ("cert", "A", "b"):   # one entry changed by one, the place random, so late rows and columns are reached
            A2 = [list(x) for x in A]; b2 = list(b); c2 = json.loads(json.dumps(c)); x = c2[-1] if w == "cert" else rng.choice(A2) if w == "A" else b2
            if x: j = rng.randrange(len(x)); x[j] += rng.choice((-1, 1))
            V.append(E(A2, b2, r["n"], tuple(c2)))
    report("panel systems (20 dearest and every 6th) with one entry off by one", V, limit=110)
if part == "huge":
    H = 2 ** 200
    for name, v in (("2^200 x = 2^200 , d = 1", E([[H]], [H], 1, ("solution", 1, [1]))), ("x = 1 with d = z = 2^200", E([[1]], [1], 1, ("solution", H, [H]))), ("0x = 1, y = -2^200", E([[0]], [1], 1, ("row", [-H]))),
                    ("m = 2^70, A empty", [2 ** 70, 0, [], [], ("certificate", 0, [1, []])]), ("n = 2^70, m = 0, no vector", [0, 2 ** 70, [], [], ("certificate", 0, [1, []])])): print(name, "| true:", truth(v), "|", *go(v))
    for w in (2, 4, 6, 8): x = 2 ** w - 1; print("%d-bit factors: %d x = %d, z = %d:" % (w, x, x * x, x), *go(E([[x]], [x * x], 1, ("solution", 1, [x]))))
    for n in (1, 10, 100): print("m = 0, n = %d, empty contradiction:" % n, *go([0, n, [], [], ("certificate", 1, [])]))
if part == "plants":
    def plant(d, f): b = json.loads(json.dumps(base)); f(b["program"]["definitions"][d]["sites"]); return b
    def neg(S): [s.__setitem__(1, "natok") for s in S.values() if s[0] == "call" and s[1] == "positive"]
    def five(S):   # length test of the input always true: compare 'five' with itself
        k = next(k for k, s in S.items() if s[0] == "length" and any(t == ["local", "check.input"] and s[1] == j for j, t in S.items()))
        S.pop(S[k][1]); S[k] = ["literal", "five"]
    def d0(S): [s.__setitem__(1, "natok") for s in S.values() if s[0] == "call" and s[1] == "positive"]
    report("plant: signed.1(0) allowed", changes(STARTS[2]), plant("signedok", neg), 60)
    report("plant: input length not tested", changes(STARTS[0]), plant("check", five), 60)
    report("plant: d = 0 allowed", changes(STARTS[0]), plant("witness", d0), 60)
