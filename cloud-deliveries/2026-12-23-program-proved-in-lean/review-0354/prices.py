"""prices.py PACKAGE EVALUATOR : own prices against the reference evaluator and against the package's recorded rows and claims.
part 1  the package's 259 recorded rows (W, C, E) against own interpreter
part 2  the package's 12 planted, 240 wrong and 7 obstruction certificates, on the evaluator, each with its exact grant
part 3  own certificates on the evaluator: exact grant ends, one less work is cut on work, one less construction on construction
part 4  the frontier family; widths against H and events against the loop count of PRICE.md"""
import collections, json, random, sys, time
from concurrent.futures import ThreadPoolExecutor
import e3price
from e3price import *
from mathside import *
P, EV = sys.argv[1:3]; only_widths = sys.argv[3:] == ["widths"]                     # "widths": the last line only
docs = {k: json.load(open(f"{P}/PROGRAM-{k}.json")) for k in ("snf", "ob")}
runs = {k: load(d["program"], d["pool"]) for k, d in docs.items()}; conv = dict(snf=snf_input, ob=ob_input)
rows = {r["id"]: r for r in map(json.loads, open(P + "/MODEL-R1.jsonl"))}
cases = json.load(open(P + "/MATRICES.json")) + [json.loads(l) for l in open(P + "/WRONG.jsonl")] + json.load(open(P + "/OBSTRUCTION.json"))
def say(name, **k): print(json.dumps({"part": name, **k}), flush=True)
mine, bad = {}, []
for c in cases:
    k = "ob" if c["id"].startswith("OB") else "snf"; x = conv[k](c["certificate"]); mine[c["id"]] = (k, x, runs[k](x)); r = rows[c["id"]]
    if mine[c["id"]][2] != (int(r["got"]), r["W"], r["C"], r["E"]): bad.append(c["id"])
say("1 recorded rows", compared=len(cases), rows=len(rows), different=bad)
def ask(job):
    k, x, w, c, want = job; return evaluator(EV, start(docs[k], x, w, c)) == want
def exact(k, x, r): return k, x, r[1], r[2], (("result", r[0]), *r[1:])
rng = random.Random(3)
if not only_widths:
  with ThreadPoolExecutor(1) as pool:
    t = time.time(); jobs = [exact(k, x, r) for k, x, r in mine.values()]; out = list(pool.map(ask, jobs))
    say("2 package's certificates on the evaluator, exact grants", planted=sum(out[:12]), wrong=sum(out[12:252]), obstruction=sum(out[252:]), different=[c["id"] for c, o in zip(cases, out) if not o], seconds=round(time.time() - t))
    T = []
    for m, n in [(0, 0), (0, 3), (3, 0), (1, 1), (1, 3), (3, 1), (2, 2), (2, 2), (2, 3), (3, 2), (3, 3), (4, 4)]:
        c = smith([[rng.randint(-9, 9) for _ in range(n)] for _ in range(m)], m, n); T.append(("snf", snf_input(c)))
        if m and n: c = json.loads(json.dumps(c)); c["D"][-1][-1] += 1; T.append(("snf", snf_input(c)))
    for m, n in [(1, 0), (1, 1), (1, 1), (2, 1), (2, 2), (2, 2), (3, 2), (2, 3), (3, 3), (4, 4)]:
        c = None
        while not c: c = obstruction([[2 * rng.randint(-9, 9) for _ in range(n)] for _ in range(m)], [rng.randint(-9, 9) for _ in range(m)], m, n)
        T.append(("ob", ob_input(c))); d = {**c, "r": c["g"]}; T.append(("ob", ob_input(d)))
    T += [(k, v) for k in ("snf", "ob") for v in (0, 5, (), NONE, (0,) * 10, (0,) * 9, (NONE,) * 10, (NONE,) * 9)]
    t = time.time(); jobs = []; count = collections.Counter()
    for k, x in T:
        r = runs[k](x); jobs.append((k, x, r[1], r[2], (("result", r[0] if type(r[0]) is int else "option.0(\u27e8\u27e9)"), *r[1:]))); count[str(jobs[-1][4][0][1])] += 1
    out = list(pool.map(ask, jobs)); say("3 own inputs on the evaluator, exact grants", same=sum(out), of=len(out), answers=count, seconds=round(time.time() - t))
    def cut(axis):
        def f(kx):
            k, x = kx; r = runs[k](x); g = (r[1] - 1, r[2]) if axis == "work" else (r[1], r[2] - 1)
            return evaluator(EV, start(docs[k], x, *g))[0] == ("cut", axis) if min(g) >= 0 else None
        return f
    few = [(k, x) for k, x in T if runs[k](x)[1] < 60000]
    for axis in ("work", "construction"): o = list(pool.map(cut(axis), few)); say(f"3 one unit less {axis}", cut_on_that_axis=o.count(True), otherwise=o.count(False), not_applicable=o.count(None))
def fam(b): a = 1 << (b - 1); return runs["snf"](snf_input(dict(m=1, n=1, A=[[a]], D=[[a]], B=[[a]], U=[[1]], Ui=[[1]], V=[[1]], Vi=[[1]], q=[])))
if not only_widths:
  f = {b: fam(b) for b in (2, 1024, 212603, 212604)}
  line = [fam(b)[1] for b in range(2, 1500)]
  say("4 frontier", rows={b: r for b, r in f.items()}, recorded=[json.loads(l) for l in open(P + "/FRONTIER.jsonl")] == [dict(bit_width=b, W=r[1], C=r[2], E=r[3], description="A=B=D=[2^(b-1)], U=Ui=V=Vi=[1]") for b, r in f.items()], increasing_2_to_1499=all(p < q for p, q in zip(line, line[1:])))
# widths: the largest natural met by any arithmetic row, against H = 2b + ceil(log2(N+1)) + 10
top = [0]
def watch(g):
    def w(x, y):
        r = g(x, y); top[0] = max([top[0]] + [bits(v) for v in (x, y, r[0]) if type(v) is int]); return r
    return w
e3price.add, e3price.sub, e3price.compare = map(watch, (add, sub, compare)); worst = -10**9; events = 0; tried = 0
for _ in range(400):
    k = rng.choice(("snf", "ob")); m, n = rng.randint(0, 5), rng.randint(0, 5); s = rng.choice((1, 9, 10**6, 10**30)); A = [[rng.choice((s, -s, rng.randint(-s, s))) for _ in range(n)] for _ in range(m)]
    c = smith(A, m, n) if k == "snf" else obstruction(A, [rng.randint(-s, s) for _ in range(m)], m, n)
    if not c: continue
    x = conv[k](c); b = max([1] + [bits(abs(v)) for f_, v0 in c.items() if f_ not in "mn" for v in ([v0] if type(v0) is int else [u for r in v0 for u in (r if type(r) is list else [r])])])
    N = max(1, m, n); top[0] = 0; r = load(docs[k]["program"], docs[k]["pool"])(x); H = 2 * b + (N + 1 - 1).bit_length() + 10
    tried += 1; worst = max(worst, top[0] - H); events = max(events, r[3] / (200 * (N + 1) ** 3 * (H + 3)))
    assert r[1] <= 30 * (H + 2) * r[3] and r[2] <= (H + 2) * r[3]
say("4 widths and events", certificates=tried, largest_width_minus_H=worst, largest_events_over_200_N1_cubed_H3=round(events, 4), row_price_bounds="held")
