"""The table of times: seconds of today's build, and each other build as a share of it; median of all rounds, and behind it the least. argv: files, last: builds"""
import json, statistics, sys
r = {}
for f in sys.argv[1:-1]:
    for n, b in json.load(open(f)).items():
        for k, v in b.items(): r.setdefault(n, {}).setdefault(k, []).extend(v)
B = sys.argv[-1].split(","); print("| | " + " | ".join(B) + " |\n|---|" + "---:|" * len(B)); G = [[[], []] for _ in B]
for n in sorted(r):
    x = r[n]; row = []
    for i, b in enumerate(B):
        m, l = statistics.median(x[b]) / statistics.median(x[B[0]]), min(x[b]) / min(x[B[0]]); G[i][0].append(m); G[i][1].append(l)
        row.append("%.2f s (%.2f)" % (statistics.median(x[b]), min(x[b])) if not i else "%.2f (%.2f)" % (m, l))
    print("| " + n + " | " + " | ".join(row) + " |")
print("| **middle** | | " + " | ".join("%.2f (%.2f)" % (statistics.median(a), statistics.median(b)) for a, b in G[1:]) + " |")
