"""eleven.py CLONE EVALUATOR : my own reading of the definitions under the theorem on 11, in Python, against known graphs and against the evaluator.
1. Over ALL rotation systems: K4 and K5 less an edge have one with Euler's count, K5 and K3,3 have none.
2. Drawn graphs (loops, double edges, single points, several parts) with a drawn rotation and an honest certificate: the program says yes exactly when the count holds.
3. The same certificates with one number changed: never a yes where the count fails or the rotation doesn't fit."""
import importlib.util, itertools, random, sys, hashlib, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
clone, ev = map(Path, sys.argv[1:3])
s = importlib.util.spec_from_file_location("run", clone / "examples/run.py"); R = importlib.util.module_from_spec(s); s.loader.exec_module(R)
tail = lambda E, d: E[d // 2][d % 2]
def parts(n, E):
    p = list(range(n))
    def f(x):
        while p[x] != x: x = p[x]
        return x
    for a, b in E: p[f(a)] = f(b)
    return [f(x) for x in range(n)]
def fits(n, E, rot): return len(rot) == n and all(sorted(r) == [d for d in range(2 * len(E)) if tail(E, d) == u] for u, r in enumerate(rot))
def faces(E, rot):
    nxt = {}
    for r in rot:
        for i, d in enumerate(r): nxt[d ^ 1] = r[(i + 1) % len(r)]
    seen, out = set(), []
    for d in sorted(nxt):
        if d not in seen:
            f = [d]; seen.add(d)
            while nxt[f[-1]] != d: f.append(nxt[f[-1]]); seen.add(f[-1])
            out.append(f)
    return out
def euler(n, E, rot):
    c = parts(n, E); F = faces(E, rot)
    return all((k := sum(c[a] == u for a, _ in E)) == 0 or sum(x == u for x in c) - k + sum(c[tail(E, f[0])] == u for f in F) == 2 for u in set(c))
def every(n, E):
    own = [[d for d in range(2 * len(E)) if tail(E, d) == u] for u in range(n)]
    return itertools.product(*[[(o[0], *q) for q in itertools.permutations(o[1:])] if o else [()] for o in own])
K = lambda n: list(itertools.combinations(range(n), 2)); K33 = [(a, b) for a in range(3) for b in range(3, 6)]
for name, n, E, want in (("K4", 4, K(4), True), ("K5 less an edge", 5, K(5)[1:], True), ("K5", 5, K(5), False), ("K3,3", 6, K33, False)):
    tot = good = 0
    for r in every(n, E): tot += 1; good += euler(n, E, r)
    print(name, tot, "rotation systems,", good, "with Euler's count"); assert (good > 0) == want
rnd = random.Random(11)
def cert(n, E, rot):
    F = faces(E, rot); m = len(E); pos = {d: (u, i) for u, r in enumerate(rot) for i, d in enumerate(r)}; pl = {d: (h, i) for h, f in enumerate(F) for i, d in enumerate(f)}
    D = [[*pos[d], *pl[d], d ^ 1] for d in range(2 * m)]; A = [None] * n
    for u in range(n):
        if A[u] is None:
            A[u] = [u, 0, m]; q = [u]
            for x in q:
                for e, (a, b) in enumerate(E):
                    for y, z in ((a, b), (b, a)):
                        if y == x and A[z] is None: A[z] = [u, A[x][1] + 1, e]; q.append(z)
    return {"rotations": [list(r) for r in rot], "darts": D, "faces": F, "forest": A}
t, _ = R.read(clone / "examples/11-planar-triangle/program.json"); image = hashlib.sha256(ev.read_bytes()).hexdigest()
def ask(a):
    i, n, E, c = a
    doc, b, claim = R.make_start(t, "planarity", {"data": {"question": {"n": n, "edges": [list(e) for e in E], "claim": "planar"}, "evidence": c}, "grant": {"W": 9000000, "C": 900000}})
    o, e, rc, caps, _ = R.acquire(ev, image, Path(tempfile.gettempdir()) / f"loom-el-{i % 2}.lock", doc, b)
    if rc or caps or e: return "no complete run"
    return R.meaning(R.observe(o, doc)[0], claim)
honest, hurt = [], []
for i in range(120):
    n = rnd.randrange(1, 6); E = [(rnd.randrange(n), rnd.randrange(n)) for _ in range(rnd.randrange(0, 6))]
    rot = [rnd.sample(o, len(o)) for o in [[d for d in range(2 * len(E)) if tail(E, d) == u] for u in range(n)]]; c = cert(n, E, rot); honest.append((i, n, E, c))
    if E:
        import copy
        b = copy.deepcopy(c); L = rnd.choice(list(b.values())); r = rnd.choice([x for x in L if x]); j = rnd.randrange(len(r)); r[j] = (r[j] + rnd.randrange(1, 4)) % (2 * len(E) + 1); hurt.append((i, n, E, b))
with ThreadPoolExecutor(2) as pool: a = list(pool.map(ask, honest)); b = list(pool.map(ask, hurt))
from collections import Counter
k = Counter((x, euler(n, E, c["rotations"])) for x, (_, n, E, c) in zip(a, honest)); print("honest certificates (answer, Euler's count holds):", dict(k)); assert set(k) == {("SHOWN", True), ("NOT_SHOWN", False)}
k = Counter((x, fits(n, E, c["rotations"]) and euler(n, E, c["rotations"])) for x, (_, n, E, c) in zip(b, hurt)); print("one number changed (answer, claim of the theorem holds):", dict(k)); assert ("SHOWN", False) not in k
