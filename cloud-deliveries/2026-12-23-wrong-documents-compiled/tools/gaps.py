"""python3 gaps.py RESULT.jsonl...   the count by verdict, and every document that is not alike, grouped by rule and by what was said"""
import json, sys
from collections import Counter, defaultdict
FINE = ("both refuse", "both answer alike", "both alike, by observer")
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
names = list(dict.fromkeys(r["start"] for r in rows))
print(len(rows), "documents")
for v, n in Counter(r["verdict"] for r in rows).most_common():
    print(f"{n:6} {v:50}", " ".join(f"{s}:{k}" for s, k in Counter(r["start"] for r in rows if r["verdict"] == v).items()))
groups = defaultdict(list)
for r in rows:
    if r["verdict"] not in FINE:
        said = r["write"] or r["emit"] or " / ".join(sorted({g[1] + " " + g[3] for g in r["whole"].values()}))
        groups[r["verdict"], r["rule"], r["ref"]["ordinary"][3][:70] or r["ref"]["ordinary"][1], said[:90]].append(r)
for k, g in sorted(groups.items()):
    print("|", " | ".join(k), "|", len(g), "|", ",".join(sorted({r["start"] for r in g})), "|", "; ".join(list(dict.fromkeys(r["what"] for r in g))[:4]))
