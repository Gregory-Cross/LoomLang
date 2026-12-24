#!/usr/bin/env python3
"""try.py EVALUATOR SHELF-EXAMPLES 0650-FOLDER PART...   parts: walk (09, nonsense), short09, code (13, nonsense), dear (13, dearest found against three bounds), less, outside
Every run gets exactly a bound as its allowance, on the reference evaluator."""
import json, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
EV, EX, D = sys.argv[1:4]; sys.path[:0] = [EX, D, D + "/program13"]
import run, allow_walk650 as W9, allow_code650 as C13
sys.set_int_max_str_digits(0); run.MAX_GRANT = 10**60; run.MAX_INPUT = 10**9
run.adapt = lambda kind, data: (data, None)
P9 = json.load(open(EX + "/09-shortest-walk/program.json")); P13 = json.load(open(EX + "/13-code-distance/program.json"))
def ask(P, x, g, sched=None):
    s, b, _ = run.make_start(P, "raw", {"data": x, "grant": {"W": g[0], "C": g[1]}})
    p = subprocess.run([EV, f"shelf/{s['start']}", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=300)
    if p.returncode: return "REFUSED " + p.stderr.decode()[:120], (0, 0)
    rows = [json.loads(l) for l in p.stdout.splitlines() if b"committed_pair" in l or b"projection" in l]
    end = next(r["projection"] for r in reversed(rows) if "projection" in r); paid = next((tuple(r["committed_pair"]) for r in reversed(rows) if "committed_pair" in r), (0, 0))
    return end.get("result") or "STOPPED " + json.dumps(end.get("stop")), paid
bits = W9.bits
def largest(x): return x if type(x) is int else max((largest(a) for a in x), default=0)
def short9(x):
    n, s, t, G, c = x; m = len(G); M = largest(x); p = len(c[4]) if c[0] == 0 else 0 if c[0] == 1 else sum(map(len, c[2:]))
    B = bits(max(6, m, (p + 3) * M)); k = 9 * m + 3 * n + 2 * p + 10
    return k * (25 * B + 17 * bits(4 * B + 4) + 55), k * (2 * B + 6)
def sharp9(x):
    """0650's formula with the theorem's hypotheses: its script also asks for (a, 0) or (0, b) in P, the theorem doesn't"""
    n, s, t, G, c = x; r = dict(n=n, m=len(G), M=largest(x))
    if c[0] == 0: r.update(route="finite", p=len(c[4]))
    elif c[0] == 1: r.update(route="noPath", p=0)
    else: a = [len(v) for v in c[2:]]; r.update(route="negative", p=max(a), pre=a[0], cyc=a[1], post=a[2])
    return W9.grant(r)
def old13(n, m, d):
    B = bits(max(6, n, m, 1 << m, d)); k = (n + 3) * (2**m + 3 * m + 4); return k * (25 * B + 20 * bits(4 * B + 4) + 62), k * (2 * B + 6)
def new13(n, m, d):
    B = bits(max(6, n, m, 1 << m, d)); k = (n + 2) * (2**m + 2 * m + 4); return k * (25 * B + 20 * bits(4 * B + 4) + 62), k * (2 * B + 7)
def sg(v): return (v, 0) if v >= 0 else (0, -v)
def walk(r, right=None, big=None):
    """a graph with evidence; right evidence first, then usually spoiled"""
    n = r.randint(1, 6); m = r.randint(0, 8); big = big or r.choice((1, 3, 10, 2**40, 2**300)); mode = r.randrange(3); neg = r.random() < .5
    pot = [0] + [r.randint(-big, big) for _ in range(n - 1)]
    E = []
    for _ in range(m):
        u, v = r.randint(1, n), r.randint(1, n); E.append((u, v, pot[v-1] - pot[u-1] + (r.choice((0, 0, r.randint(0, big))))))
    s = 1; t = r.randint(1, n); INF = None
    if mode == 2 and m: u, v, w = E[0]; E.append((v, u, -w - 1))
    G = tuple((u, v, sg(w)) for u, v, w in E); m = len(G)
    reach = {s}; back = {t}
    for _ in range(n): reach |= {v for u, v, w in E if u in reach}; back |= {u for u, v, w in E if v in back}
    S = tuple(int(i in reach) for i in range(1, n + 1)); T = tuple(int(i in back) for i in range(1, n + 1))
    # Bellman-Ford with paths
    d = {s: (0, ())}
    for _ in range(n - 1):
        for i, (u, v, w) in enumerate(E, 1):
            if u in d and (v not in d or d[u][0] + w < d[v][0]): d[v] = (d[u][0] + w, d[u][1] + (i,))
    if mode == 0:
        P = tuple(sg(d[i][0]) if i in d else (0, 0) for i in range(1, n + 1)); c = [0, S, T, P, d[t][1] if t in d else ()]
    elif mode == 1: c = [1, S]
    else: c = [2, r.randint(0, n + 1), tuple(r.randint(0, m + 1) for _ in range(r.randint(0, 5))), (1, m) if m > 1 else (1,), tuple(r.randint(0, m + 1) for _ in range(r.randint(0, 5)))]
    kind = "right" if right else r.choice(("right", "masks", "huge masks", "P", "path", "long path", "huge ids", "loop path", "all"))
    any_ = lambda: r.randrange(2**r.choice((1, 3, 20, 200)))
    if kind in ("masks", "all") : c[1:1 + (2 if mode == 0 else 1)] = [tuple(r.randrange(3) for _ in range(n)) for _ in range(2 if mode == 0 else 1)] if mode < 2 else [c[1]]
    if kind == "huge masks" and mode < 2: c[1] = tuple(any_() for _ in range(n))
    if kind in ("P", "all") and mode == 0: c[3] = tuple((any_(), any_()) for _ in range(n))
    if kind == 'right' and mode == 2 and E: s = t = E[0][0]; c = [2, s, (), (1, m), ()] if r.random() < .5 else [2, s, (1, m), (1, m, 1, m), (1, m) * 3]
    j = 4 if mode == 0 else 3 if mode == 2 else None
    if j:
        if kind in ("path", "all"): c[j] = tuple(r.randint(0, m + 2) for _ in range(r.randint(0, n)))
        if kind == "long path": c[j] = tuple(r.randint(0, m + 1) for _ in range(r.randint(n, 3 * n + 4)))
        if kind == "huge ids": c[j] = tuple(any_() for _ in range(r.randint(1, n)))
        if kind == "loop path" and E:
            k = 2 * n; seq = []; at = s
            for _ in range(k):
                o = [i for i, e in enumerate(E, 1) if e[0] == at]
                if not o: break
                i = r.choice(o); seq.append(i); at = E[i-1][1]
            c[j] = tuple(seq)
    return ("distance", "no walk", "no least")[mode], kind, (n, s, t, G, tuple(c))
def go(P, cases, bound):
    with ThreadPoolExecutor(3) as ex: return list(ex.map(lambda x: ask(P, x, bound(x)), cases))
def table(rows, title):
    by = {}
    for key, end, paid, g in rows: by.setdefault(key, []).append((end, paid[0] / g[0], paid[1] / g[1]))
    print(title)
    for k, v in sorted(by.items()):
        ends = {}
        for e, *_ in v: e = e.split("⟨")[0][:40]; ends[e] = ends.get(e, 0) + 1
        print(f"  {k}: {len(v)} runs {ends}; used at most {max(a for _, a, _ in v):.2f} work, {max(b for *_, b in v):.2f} construction")
    print("  without an answer:", sum(e.startswith(("STOP", "REF")) for _, e, _, _ in rows), "of", len(rows))
def part_walk(bound=sharp9, name="the sharp bound"):
    r = random.Random(650); cs = [walk(r) for _ in range(330)] + [walk(r, True) for _ in range(90)]
    print('  inside the check of its script:', sum(W9.valid(x) for *_, x in cs), 'of', len(cs))
    out = go(P9, [x for *_, x in cs], bound); table([(a, e, p, bound(x)) for (a, k, x), (e, p) in zip(cs, out)], "09, " + name)
    worse = [short9(x)[i] / sharp9(x)[i] for *_, x in cs for i in (0, 1)]; print(f"  short formula / sharp bound: {min(worse):.3f} to {max(worse):.3f}")
def part_short09(): part_walk(short9, "the short formula")
def part_less():
    r = random.Random(9); n = 0; ok = 0
    for i in range(24):
        a, k, x = walk(r); e, p = ask(P9, x, sharp9(x)); one = ask(P9, x, p)[0], ask(P9, x, (p[0] - 1, p[1]))[0], ask(P9, x, (p[0], p[1] - 1))[0]
        n += 1; ok += one[0] == e and one[1].startswith("STOP") and one[2].startswith("STOP")
    print(f"exactly the price answers, one unit less of either stops: {ok} of {n}")
def add(a, b): return tuple(x ^ y for x, y in zip(a, b))
def right(G, n):
    W = [(0,) * n]
    for g in G: W += [add(w, g) for w in W]
    ws = [sum(w) for w in W]; d = min([w for w in ws if w] or [0]); k = next((i for i, w in enumerate(ws) if w == d and w), 0)
    return n, tuple(G), max(d, 1), 0, (tuple(k >> i & 1 for i in range(len(G))), W[k]), tuple(W)
def spoil(r, x):
    n, G, d, _, (c, w), W = x; m = len(G); bit = lambda k: tuple(r.getrandbits(1) for _ in range(k)); kind = r.randrange(6)
    if kind == 1: d = r.getrandbits(r.choice((3, 40, 3000)))
    if kind == 2: c = bit(m)
    if kind == 3: w = bit(n)
    if kind == 4: k = r.randrange(len(W)); W = W[:k] + (bit(n),) + W[k+1:]
    if kind == 5: c, w, W = bit(m), bit(n), tuple(bit(n) for _ in W)
    return n, G, d, 0, (c, w), W
def part_code():
    r = random.Random(13); cs = []
    for i in range(120): n, m = r.randint(0, 7), r.randint(0, 5); cs.append(spoil(r, right([tuple(r.getrandbits(1) for _ in range(n)) for _ in range(m)], n)))
    assert all(C13.valid(x) for x in cs)
    out = go(P13, cs, C13.allowance); table([("13", e, p, C13.allowance(x)) for x, (e, p) in zip(cs, out)], "13, the sharp bound of 0650")
def part_dear():
    r = random.Random(3); print("m n | dearest found | 0650 | new short | short of patch v")
    for m, n in [(1, 3), (2, 4), (3, 7), (4, 8), (5, 5), (5, 31), (6, 20), (8, 4), (1, 100), (3, 60), (10, 2)]:
        styles = [[tuple(r.getrandbits(1) for _ in range(n)) for _ in range(m)], [tuple(int(j == i % n or j == n - 1) for j in range(n)) for i in range(m)], [tuple(int(j % m == i) for j in range(n)) for i in range(m)], [(1,) * n] * m]
        xs = [right(G, n) for G in styles]; got = go(P13, xs, lambda x: old13(n, m, x[2])); d = max(x[2] for x in xs)
        best = max(p[0] for _, p in got), max(p[1] for _, p in got); f = lambda g: f"{g[0]} {g[1]} ({g[0]/best[0]:.2f} {g[1]/best[1]:.2f})"
        print(m, n, "|", *best, "|", f(C13.grant(n, m, d)), "|", f(new13(n, m, d)), "|", f(old13(n, m, d)), flush=True)
def part_outside():
    x = (3, 1, 3, ((1, 2, (2, 0)), (2, 3, (0, 1))), (0, (1, 1, 1), (1, 1, 1), ((0, 0), (2, 0), (1, 0)), (1, 2))); n, s, t, G, c = x
    for name, y in {"right": x, "S too short": (n, s, t, G, (0, (1, 1), *c[2:])), "S too long": (n, s, t, G, (0, (1,) * 40, *c[2:])), "P is a list of numbers": (n, s, t, G, (0, c[1], c[2], (0, 2, 1), c[4])), "path with a number of 1200 digits": (n, s, t, G, (*c[:4], (1, 2**4000)))}.items():
        try: g = W9.allowance(y); w = "inside"
        except ValueError: g = short9(y); w = "outside, short formula"
        print(" ", name, "|", w, g, "|", *ask(P9, y, g))
if __name__ == "__main__":
    for a in sys.argv[4:]: globals()["part_" + a]()
