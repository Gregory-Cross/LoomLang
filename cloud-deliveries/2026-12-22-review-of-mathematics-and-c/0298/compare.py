"""Compare the author's COUNTS.json with cycles.c, re-derive the prefix counts by a level-by-level merge, and the totals
by Roselle's product. usage: python3 -B compare.py CYCLES_BINARY COUNTS.json REPORT.md"""
import json, re, subprocess, sys
from collections import Counter
from math import comb
exe, counts, report = sys.argv[1:4]
def table(n, plant=0):
    out = {}
    for l in subprocess.run([exe, str(n), str(plant)], capture_output=True, text=True).stdout.splitlines()[:-1]:
        k, v = l.split(" : "); out[tuple(map(int, k.split(",")))] = int(v.split()[1])
    return out
def nodes(n):
    """States (last rank among the remaining, D) with multiplicity instead of single prefixes: the same tree, merged.
    A child is a node; it is cut if no completion (interval, or set of all possible future differences) fits."""
    fut = {(0, 0): {0}}
    for m in range(1, n + 1):
        for r in range(m + 1 if m < n else 1): fut[m, r] = {t - (n - m) * (t < r) + z for t in range(m) for z in fut[m - 1, t]}
    res = []
    for exact in (0, 1):
        level = Counter({(0, 0): 1}); seen = cut = 0
        for m in range(n, -1, -1):
            k = n - m; nxt = Counter()
            for (r, d), c in level.items():
                seen += c
                ok = (-d in fut[m, r]) if exact else (-comb(m, 2) <= d <= sum(range(k, n)))
                if not ok: cut += c; continue
                for t in range(m): nxt[t, d + t - (k if t < r else 0)] += c
            level = nxt
        res += [seen, cut]
    return res + [len(fut)]
def roselle(n):
    """H_n = (p)_n (q)_n [z^n] prod_{a,b} 1/(1-p^a q^b z); diagonal mass of H_n by the power-sum recursion h_n = (1/n) sum p_k h_{n-k}.
    Evaluated by exact integers: number of maps = coefficients in p,q up to degree C(n,2)."""
    N = comb(n, 2) + 1
    def mul(A, B):
        R = [[0] * N for _ in range(N)]
        for i, ra in enumerate(A):
            for j, x in enumerate(ra):
                if x:
                    for u in range(N - i):
                        rb = B[u]; rr = R[i + u]
                        for w in range(N - j):
                            if rb[w]: rr[j + w] += x * rb[w]
        return R
    P = lambda k: [[int(i % k == 0 and j % k == 0) for j in range(N)] for i in range(N)]
    h = [[[int(i == j == 0) for j in range(N)] for i in range(N)]]
    for m in range(1, n + 1):
        S = [[0] * N for _ in range(N)]
        for k in range(1, m + 1):
            M = mul(P(k), h[m - k]); S = [[a + b for a, b in zip(x, y)] for x, y in zip(S, M)]
        assert all(x % m == 0 for r in S for x in r); h.append([[x // m for x in r] for r in S])
    H = h[n]
    for k in range(1, n + 1):
        for i in range(N - 1, k - 1, -1): H[i] = [a - b for a, b in zip(H[i], H[i - k])]
        for r in H:
            for j in range(N - 1, k - 1, -1): r[j] -= r[j - k]
    return sum(H[i][i] for i in range(N)), sum(map(sum, H))
rows = json.load(open(counts)); rep = open(report, encoding="utf8").read()
for row in rows:
    n = row["n"]; mine = table(n); his = {tuple(k): v for k, v in row["counts"]}
    a, b, c, d, st = nodes(n)
    ok = mine == his, sum(mine.values()) == row["total"], [a, b, c, d, st] == [row[x] for x in ("interval_nodes", "interval_drops", "exact_nodes", "exact_drops", "suffix_states")]
    line = f"| {n} | "; r = next(l for l in rep.splitlines() if l.startswith(line)); nums = [int(x.replace(",", "")) for x in r.strip("| ").split("|")]
    ok += (nums[2:] == [sum(mine.values()), len(mine), a, c],)
    print(n, "types", len(mine), "sum", sum(mine.values()), "nodes", (a, b, c, d, st), "rows,total,nodes,report", ok, "Roselle", roselle(n) if n <= 7 else "-",
          "plants differ", [table(n, x) != his for x in (1, 2)])
n8 = {tuple(map(int, k.split(","))): int(v) for k, v in re.findall(r"^\| ([\d,]+) \| (\d+) \|$", rep, re.M) if sum(map(int, k.split(","))) == 8}
print("report n=8 table:", n8 == table(8), len(n8)); bad = dict(n8); bad[8,] += 1; print("planted 450 seen:", bad != table(8))
