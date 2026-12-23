"""Second look at 0306 by the coordinator.  python3 -B second_look_0306.py REF START_OF_0306 START_OF_REVIEW_0268
Own tables, own check by all 2,380 four-sets, both programs on the reference evaluator; the last record is read."""
import itertools, json, random, sys
import ref
R = sys.argv[1]; D = [json.load(open(f)) for f in sys.argv[2:4]]
SQ = {x * x % 17 for x in range(1, 17)}; paley = [[int((j - i) % 17 in SQ) for j in range(17)] for i in range(17)]
def right(g): return len(g) == 17 and all(len(r) == 17 and set(r) <= {0, 1} for r in g) and all(g[i][i] == 0 and g[i][j] == g[j][i] for i in range(17) for j in range(17)) and \
    not any(len({g[a][b] for a, b in itertools.combinations(q, 2)}) == 1 for q in itertools.combinations(range(17), 4))
def ask(d, g):
    d = json.loads(json.dumps(d)); p = d["pool"]; top = d["admissions"]["input"]; val = {json.dumps(v): k for k, v in p.items() if isinstance(v, int)}
    for k in [k for k, v in p.items() if isinstance(v, list) and v[0] == "tuple" and len(v[1]) == 17 and k != top]: del p[k]
    def put(e):
        if json.dumps(e) not in val: val[json.dumps(e)] = "y%d" % len(val); p[val[json.dumps(e)]] = e
        return val[json.dumps(e)]
    p[top] = ["tuple", [put(["tuple", [put(x) for x in r]]) for r in g]]
    x, out, err = ref.run(R, d); return json.loads(out[out.rstrip().rfind(b"\n") + 1:])["projection"].get("result", "stop") if x == 0 else err.strip()
def table(d):
    p = d["pool"]; return [[p[x] for x in p[r][1]] for r in p[d["admissions"]["input"]][1]]
print("both files hold the table of squares modulo 17:", [table(d) == paley for d in D], "right by all four-sets:", right(paley))
r = random.Random(3); T = []
def perm(g): s = r.sample(range(17), 17); return [[g[a][b] for b in s] for a in s]
for _ in range(2): T.append(("renamed", perm(paley)))
for n in range(12):  # exchange ab, cd for ac, bd: sums stay 8, table symmetric
    g = perm(paley)
    for _ in range(1 + n % 3):
        while True:
            a, b, c, e = r.sample(range(17), 4)
            if g[a][b] and g[c][e] and not g[a][c] and not g[b][e]: break
        for x, y, v in ((a, b, 0), (c, e, 0), (a, c, 1), (b, e, 1)): g[x][y] = g[y][x] = v
    T.append(("sums kept", g))
for low in (0, 1):  # wrong on one side of the diagonal only, sums kept
    g = [q[:] for q in paley]; i, js = (16, range(16)) if low else (0, range(1, 17)); one = next(j for j in js if g[i][j]); no = next(j for j in js if not g[i][j]); g[i][one], g[i][no] = 0, 1; T.append(("one side only", g))
g = [q[:] for q in paley]  # a pair of ones moved together in one cell
i = 5; o = [j for j in range(17) if g[i][j]]; g[i][o[0]], g[i][o[1]] = 2, 0; T.append(("a 2 for two 1s", g))
bad = 0; count = {}
for name, g in T:
    w = right(g)
    for k, d in zip(("0306", "0268"), D): a = ask(d, g); count[k, name, w, str(a)] = count.get((k, name, w, str(a)), 0) + 1; bad += (a == 1) != w
for k, v in sorted(count.items()): print("%s %-14s right %-5s answer %s: %d" % (*k, v))
print("answers that disagree with the check:", bad)
s = D[0]["program"]["definitions"]["main"]; m = json.loads(json.dumps(D[0])); f = m["program"]["definitions"]["adjoin"]; f["sites"] = {"x": next(v for q in m["program"]["definitions"].values() for v in q["sites"].values() if v[0] == "literal" and m["pool"][v[1]] == 0)}; f["root"] = "x"
print("planted, adjoin always 0: accepted wrong tables", sum(ask(m, g) == 1 and not right(g) for n, g in T))
