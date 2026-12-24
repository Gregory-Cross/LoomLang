#!/usr/bin/env python3
"""thirteen.py EVALUATOR EXAMPLES-FOLDER-WITH-allow.py 0646-FOLDER PART
part `nonsense`: 120 questions to program 13 with evidence of the right form and nonsense in it, each given exactly the proved allowance;
part `outside`: evidence that examples/run.py lets through and the theorem doesn't speak of; part `worst`: where the least is left over."""
import itertools, json, random, subprocess, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
EV, EX, D, PART = sys.argv[1:5]; sys.path[:0] = [EX, D]
import allow, allow_code646 as A, run
sys.set_int_max_str_digits(0); T = json.load(open(EX + "/13-code-distance/program.json"))
def doc(x, W=10**12, C=10**12):
    n, G, d, _, wit, low = x; j = lambda v: [j(a) for a in v] if isinstance(v, tuple) else v
    old, run.MAX_GRANT, run.MAX_INPUT = run.MAX_GRANT, 10**15, 10**9
    return run.make_start(T, "code", {"data": {"question": {"n": n, "G": j(G), "d": d, "claim": "plain"}, "evidence": {"witness": j(wit), "lower": j(low)}}, "grant": {"W": W, "C": C}})
def ask(x, W, C):
    s, b, _ = doc(x, W, C); p = subprocess.run([EV, f"shelf/{s['start']}", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    if p.returncode: return "refused " + p.stderr.decode()[:100], (0, 0)
    rows = [json.loads(l) for l in p.stdout.splitlines() if b"committed_pair" in l or b"projection" in l]
    end = next(r["projection"] for r in reversed(rows) if "projection" in r); paid = next((tuple(r["committed_pair"]) for r in reversed(rows) if "committed_pair" in r), (0, 0))
    return end.get("result") or "STOPPED " + json.dumps(end.get("stop")), paid
def add(a, b): return tuple(x ^ y for x, y in zip(a, b))
def words(G, n):
    out = [(0,) * n]
    for g in G: out += [add(w, g) for w in out]
    return tuple(out)
def right(G, n, pick=None):
    """The dearest right evidence: the claim d is the least weight; the witness is a word of that weight, by choice number `pick` among them."""
    W = words(G, n); ws = [sum(w) for w in W]; d = min([w for w in ws if w] or [0]); k = [i for i, w in enumerate(ws) if w == d and w] or [0]; k = k[0 if pick is None else pick % len(k)]
    return n, tuple(G), max(d, 1), 0, (tuple(k >> i & 1 for i in range(len(G))), W[k]), W
def spoil(r, x):
    n, G, d, _, (c, w), W = x; kind = r.choice(("right", "d", "huge d", "coef", "word", "both", "row", "rows", "all random", "ones", "swap")); flip = lambda t: tuple(b ^ (i == at) for i, b in enumerate(t)) if t else t
    at = r.randrange(max(1, n)); bit = lambda k: tuple(r.getrandbits(1) for _ in range(k)); m = len(G)
    if kind == "d": d = r.randint(1, n + 3)
    if kind == "huge d": d = r.getrandbits(r.choice((40, 300, 3000))) + 1
    if kind == "coef": c = bit(m)
    if kind == "word": w = flip(w)
    if kind == "both": c, w = bit(m), bit(n)
    if kind == "row": k = r.randrange(len(W)); W = W[:k] + (flip(W[k]),) + W[k + 1:]
    if kind == "rows": W = W[:1] + tuple(bit(n) for _ in W[1:])
    if kind == "all random": c, w, W = bit(m), bit(n), tuple(bit(n) for _ in W)
    if kind == "ones": c, w, W = (1,) * m, (1,) * n, ((1,) * n,) * len(W)
    if kind == "swap" and len(W) > 2: W = W[:-2] + (W[-1], W[-2])
    return kind, (n, G, d, 0, (c, w), W)
def cost(x): W, C, end = allow.count(doc(x)[0]); return W, C
def job(x): return x, cost(x), A.allowance(x)
def nonsense():
    r = random.Random(1316); cases = []
    for i in range(120):
        m, n = (0, 0) if i == 0 else (0, 3) if i == 1 else (2, 0) if i == 2 else (r.randint(1, 5), r.randint(1, 7)); G = tuple(tuple(r.getrandbits(1) for _ in range(n)) for _ in range(m)); cases.append(spoil(r, right(G, n, r.randrange(9))))
    assert all(A.valid(x) for _, x in cases)
    with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda t: ask(t[1], *A.allowance(t[1])), cases))
    ends, by, wrong = {}, {}, 0
    for (k, x), (end, paid) in zip(cases, got):
        g = A.allowance(x); ends[end[:24]] = ends.get(end[:24], 0) + 1; wrong += paid != cost(x); u = by.setdefault(k, []); u.append((paid[0] / g[0], paid[1] / g[1]))
    print("endings:", ends); print("price of the evaluator is not the price counted by allow.py:", wrong, "of", len(cases))
    for k, u in by.items(): print(f"  {k}: {len(u)} cases, of the allowance used at most {max(a for a, _ in u):.3f} work, {max(b for _, b in u):.3f} construction; at least {min(a for a, _ in u):.3f}")
def outside():
    x = right(((1, 0, 1), (0, 1, 1)), 3); n, G, d, _, (c, w), W = x; g = A.grant(n, 2, d); big = 2**4000; t = (0,) * 60
    for name, y in {"right": x, "a number of 1200 digits in the last row": (n, G, d, 0, (c, w), W[:-1] + ((big, 0, 0),)), "the same in the word": (n, G, d, 0, (c, (big, big, big)), W), "the same in the choice": (n, G, d, 0, ((big, 1), w), W),
                    "all rows of the list twice": (n, G, d, 0, (c, w), W + W), "no list": (n, G, d, 0, (c, w), ()), "a row of 60": (n, G, d, 0, (c, w), (t,) + W[1:]), "a row that is a number": (n, G, d, 0, (c, w), (5,) + W[1:]), "the word is a number": (n, G, d, 0, (c, 7), W),
                    "numbers of 1200 digits in every row": (n, G, d, 0, (c, w), W[:1] + ((big, big, big),) * 3)}.items():
        end, paid = ask(y, *g); need = cost(y); print(f"  {name}: {'inside' if A.valid(y) else 'outside'}; with {g}: {end}; would need {need}")
    y = (1, ((1,),), 1, 0, ((1,), (big,)), ((0,), (1,))); g = A.grant(1, 1, 1); print(f"  1 row of 1 place, the word a number of 1200 digits: {'inside' if A.valid(y) else 'outside'}; with {g}: {ask(y, *g)[0]}; would need {cost(y)}")
def worst():
    r = random.Random(7); xs = []
    for m, n in itertools.product(range(4), range(4)):
        for G in itertools.product(itertools.product((0, 1), repeat=n), repeat=m): xs += [right(G, n, k) for k in range(2)]
    exhaustive = len(xs)
    for m, n in [(1, 8), (1, 15), (1, 16), (1, 40), (1, 100), (2, 31), (2, 60), (3, 7), (3, 16), (3, 31), (4, 4), (4, 7), (4, 15), (5, 5), (5, 15), (6, 3), (6, 7), (7, 1), (7, 2), (7, 7), (8, 1), (8, 3), (9, 1), (10, 1), (0, 60)]:
        for style in ("random", "ones", "unit", "zero", "last"):
            G = tuple(tuple(r.getrandbits(1) if style == "random" else int(style == "ones" or style == "unit" and j == i % n or style == "last" and j == n - 1) for j in range(n)) for i in range(m)); xs.append(right(G, n))
    with ProcessPoolExecutor(3) as ex: got = [g for g in ex.map(job, xs, chunksize=8)]
    print(f"{len(xs)} questions with the dearest right evidence, {exhaustive} of them every G with up to 3 rows of up to 3; none dearer than the allowance:", all(p[0] <= g[0] and p[1] <= g[1] for _, p, g in got))
    for axis, name in ((0, "work"), (1, "construction")):
        for x, p, g in sorted(got, key=lambda t: -t[1][axis] / t[2][axis])[:4]: print(f"  {name}: {p[axis] / g[axis]:.3f} of the allowance used, rows {len(x[1])}, places {x[0]}, d {x[2]}; paid {p}, allowed {g}, G {str(x[1])[:60]}")
    r_ = sorted(got, key=lambda t: t[1][0] / t[2][0])[0]; print(f"  least used: {r_[1][0] / r_[2][0]:.3f}, rows {len(r_[0][1])}, places {r_[0][0]}")
if __name__ == "__main__": globals()[PART]()
