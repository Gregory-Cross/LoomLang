"""python3 -B table.py S x : the tables of REVIEW.md from matrix-*.jsonl (real planted runs)."""
from banks import *
R = {}
for f in sorted(S.glob("matrix-*.jsonl")):
    for l in open(f): r = json.loads(l); R[r["id"]] = r
_, F, _ = author(); print(len(R), "faults; errors:", [r for r in R.values() if "error" in r])
for i, r in R.items():
    if i[0] in "FN": print(i, "|", " | ".join("%d %s" % (len(r["bank"][k]), r["bank"][k][0] if r["bank"][k] else "") for k in ("T1", "T3a", "T3b", "T3c", "A17")))
K = [r for i, r in R.items() if i[0] == "K"]
for k in ("T1", "T3a", "T3b", "T3c", "A17"):
    print(k, "keys noticed", sum(bool(r["bank"][k]) for r in K), "by a real planted run of a witness", sum(bool(r["direct"][k]) for r in K), "| not noticed, whole bank run:", " ".join(r["id"] for r in K if not r["direct"][k] and r["whole"][k]))
A = {i for i, r in R.items() if any(r["direct"].values())}
for name, ks in (("T1", ["T1"]), ("T1+52", ["T1", "T3a"]), ("T1+132", ["T1", "T3b"]), ("T1+52+132", ["T1", "T3a", "T3b"]), ("132", ["T3b"]), ("17", ["A17"])): print(name, "misses", " ".join(sorted(i for i in A if not any(R[i]["direct"][k] for k in ks))) or "none")
print("in no bank:", " ".join(sorted(set(R) - A)))
