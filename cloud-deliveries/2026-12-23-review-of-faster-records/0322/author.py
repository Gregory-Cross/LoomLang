"""python3 -B author.py FOLDER : counts of the author's report, taken again from the raw logs of the delivery."""
import base64, collections, gzip, json, sys
from pathlib import Path
A = Path(sys.argv[1])
def rows(n):
    p = sorted(A.glob(n + ".gz.b64.*")); b = gzip.decompress(base64.b64decode(b"".join(x.read_bytes() for x in p))) if p else (A / n).read_bytes(); return [json.loads(l) for l in b.splitlines()]
m = rows("MEASURE.jsonl"); ok = [r for r in m if r.get("measured")]; fr = [(r["frames"][f]["bytes"], r["assembly_prologue"][f]["prologue_bytes"]) for r in ok for f in r["frames"]]
print("designs", len(m), "measured", len(ok), "functions", len(fr), "su = prologue", sum(a == b for a, b in fr))
for v in ("old", "new"):
    f = rows("FINISH-%s.jsonl" % v); print(v, "admitted", sum(r["accepted"] for r in f), "of", len(f), "B equal", sum(bool(r.get("B_match")) for r in f), "largest B", max(r["B"] for r in f if r["accepted"]))
    print("  4000-rule:", {k: (max((r["size"] for r in ok if r["version"] == v and r["family"] == k and max(x["bytes"] for x in r["frames"].values()) < 4000), default=None), min((r["size"] for r in ok if r["version"] == v and r["family"] == k and max(x["bytes"] for x in r["frames"].values()) >= 4000), default=None)) for k in sorted({r["family"] for r in ok})})
R = rows("RUN.jsonl"); c = collections.Counter(); both = eq = 0; kinds = collections.Counter()
for r in R:
    n = r["native"]; h = {v: n.get(v, {}).get("sha256") for v in ("old", "new")}; q = r["reference"].get("sha256")
    for v in h: c[v, "not run" if not h[v] else "= reference" if h[v] == q else "differs"] += 1
    if h["old"] and h["new"]: both += 1; eq += h["old"] == h["new"]; kinds[(n["old"]["terminal"]["kind"] if type(n["old"]["terminal"]) is dict else n["old"]["terminal"])] += 1
print("run rows", len(R), dict(c), "both", both, "equal", eq, "endings where both ran", dict(kinds)); print("rows that differ:", sorted({(r["design"], r["branch"], r["observer"]) for r in R for v in ("old", "new") if r["native"].get(v, {}).get("sha256") and r["native"][v]["sha256"] != r["reference"].get("sha256")}))
