"""measure.py EVALUATOR DOT-PROGRAM: answers and prices of three programs for the question of program 13, on edition 4's evaluator.

The old program runs under edition 3's profile, the two others under a4-pair. The answer is computed here too, by counting."""
import copy, itertools, json, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
P = {"old": ("a3b-pair", ROOT / "examples/13-code-distance/program.json"), "xor": ("a4-pair", Path(sys.argv[2])), "rows": ("a4-pair", HERE / "program.json")}
T = {k: json.loads(f.read_text(encoding="utf-8")) for k, (_, f) in P.items()}

def words(G, n):
    return [[sum(G[i][j] for i in range(len(G)) if s >> i & 1) % 2 for j in range(n)] for s in range(2 ** len(G))]

def run(arm, n, G, d, trap=None):
    t = copy.deepcopy(T[arm]); pool = t["pool"]; memo = {}
    def val(v):
        key = json.dumps(v)
        if key not in memo:
            same = next((k for k, w in pool.items() if isinstance(v, int) and isinstance(w, int) and w == v), None)
            if same is None and v != []:
                node = v if isinstance(v, int) else ["tuple", [val(x) for x in v]]; same = f"i{len(pool)}"; pool[same] = node
            memo[key] = same or "empty"
        return memo[key]
    W = words(G, n)
    if arm == "rows": x = [n, G, d]
    else:
        i = min((s for s in range(len(W)) if sum(W[s]) == d), default=0)
        x = [n, G, d, 0, [[i >> j & 1 for j in range(len(G))], W[i]], W]
    if trap is not None: x = trap
    t.update(batch="R", start="r", admissions={"h0": val(x)}, offered=["h0"], grant={"W": 10**9, "C": 10**9}, selection=None,
             context={"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": P[arm][0]},
                      "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"})
    d0 = t["program"]["definitions"][t["program"]["entry"]]; t["selection"] = [t["program"]["entry"], d0["root"], 1]
    b = json.dumps(t, ensure_ascii=False).encode()
    p = subprocess.Popen([sys.argv[1], "R/r", "ordinary", "program-stdin", str(len(b))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p.stdin.write(b); p.stdin.close(); paid, end, size = None, None, 0
    for line in p.stdout:
        size += len(line); r = json.loads(line)
        if r.get("kind") == "private-event": paid = r["committed_pair"]
        elif r.get("kind") == "public-projection": end = r["projection"]
    err = p.stderr.read().decode(); 
    if p.wait() or end is None: raise SystemExit(f"{arm}: {err[:300]}")
    return end.get("result", json.dumps(end, ensure_ascii=False)), paid, size

def least(G, n): return min((sum(w) for w in words(G, n) if any(w)), default=0)

def main():
    unit = lambda n, m: [[int(j == i % n) for j in range(n)] for i in range(m)]
    rnd = random.Random(588)
    good = lambda n, m: [[int(j == i or (j >= m and rnd.random() < .5)) for j in range(n)] for i in range(m)]
    hamming = [[1,0,0,0,0,1,1],[0,1,0,0,1,0,1],[0,0,1,0,1,1,0],[0,0,0,1,1,1,1]]
    cases = [("shelf, input 1", 3, [[1,1,1]])] + [(f"Dot's grid, {n}x{m}", n, unit(n, m)) for n, m in ((4,2),(8,3),(16,4),(32,4))] + [("Hamming, 7x4", 7, hamming)] + [(f"drawn, {n}x{m}", n, good(n, m)) for n, m in ((8,4),(16,4),(16,6),(32,4),(32,6),(64,4))]
    jobs = [(name, n, G, least(G, n), arm) for name, n, G in cases for arm in T]
    with ThreadPoolExecutor(3) as ex: out = list(ex.map(lambda j: run(j[4], j[1], j[2], j[3]), jobs))
    print("| Code, places x rows | d | old W/C | Dot's | | rows as numbers | |\n|---|---|---|---|---|---|---|")
    for i, (name, n, G) in enumerate(cases):
        a, b, c = out[3 * i:3 * i + 3]
        assert all(r[0].startswith("code.0") for r in (a, b, c)), (name, a, b, c)
        f = lambda q: f"{q[1][0]:,}/{q[1][1]:,}"; g = lambda q: f"{100 * (q[1][0] - a[1][0]) / a[1][0]:+.1f} %"
        print(f"| {name} | {least(G, n)} | {f(a)} | {f(b)} | {g(b)} | {f(c)} | {g(c)} |")
    # answers of the new program against counting: every d from 0 to n + 1 on small codes
    small = [(n, [list(r) for r in G]) for n in (1, 2, 3) for m in (0, 1, 2) for G in itertools.product(itertools.product((0, 1), repeat=n), repeat=m)]
    small += [(n, [[rnd.randrange(2) for _ in range(n)] for _ in range(m)]) for n, m in ((4,3),(5,3),(6,3),(6,2)) for _ in range(6)]
    jobs = [(n, G, d) for n, G in small for d in range(n + 2)]
    with ThreadPoolExecutor(3) as ex: ans = list(ex.map(lambda j: run("rows", *j)[0], jobs))
    count = {}
    for (n, G, d), r in zip(jobs, ans):
        want = d == least(G, n) and d > 0
        key = ("yes" if r.startswith("code.0") else "no", "right" if r.startswith("code.0") == want else "WRONG"); count[key] = count.get(key, 0) + 1
    print("\nanswers of the new program against counting:", {" ".join(k): v for k, v in sorted(count.items())})
    for name, x in (("a 2 in a row", [2, [[1, 2]], 1]), ("a short row", [2, [[1]], 1]), ("no matrix", [2, 7, 1]), ("d a tuple", [2, [[1, 1]], [1]]), ("four fields", [2, [[1, 1]], 2, 0])):
        print(f"{name}: {run('rows', 0, [], 0, x)[0]}")
if __name__ == "__main__": main()
