"""tables.py : the two tables of MEASURES.md from results/patched.jsonl and results/unpatched.jsonl."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "results"
A, B = ({(r["kind"], r["n"]): r for r in map(json.loads, open(R / f))} for f in ("patched.jsonl", "unpatched.jsonl"))
names = dict(sum="1 sum of a list", pairs="2 every pair", lookup="3 lookups", edges="4 edges with signs")
t = lambda r: "%.2f / %s" % (r["cpu"], format(r["rss"], ","))
print("| Program | size | lines | record, MB | evaluator now: s / KB | with the patches: s / KB | compiled: s / KB |\n|---|---:|---:|---:|---:|---:|---:|")
for k in names:
    for q, n in sorted(A):
        if q == k:
            a, b = A[q, n], B.get((q, n))
            print("| %s | %s | %s | %.1f | %s | %s | %s |" % (names[k], format(n, ","), format(a["events"], ","), a["evaluator"]["bytes"] / 1e6, t(b["evaluator"]) if b else "NOT RUN", t(a["evaluator"]), t(a["compiled"])))
kinds = ["local", "literal", "get", "length", "tuple", "call", "compare", "add", "sub", "?", "entry", "projection"]
print("\n| Program | " + " | ".join(x if x != "?" else "choice lines" for x in kinds) + " |\n|---|" + "---:|" * len(kinds))
for k, n in (("sum", 1770), ("sum", 17500), ("pairs", 55), ("pairs", 178), ("lookup", 1250), ("lookup", 12400), ("edges", 38), ("edges", 123)):
    d = A[k, n]["kinds"]
    print("| %s %s | " % (k, format(n, ",")) + " | ".join("%s × %s" % (format(d[x][0], ","), format(round(d[x][1] / d[x][0]), ",")) if x in d else "-" for x in kinds) + " |")
print("\nequal:", all(r["equal"] for r in [*A.values(), *B.values()]), len(A), len(B))
