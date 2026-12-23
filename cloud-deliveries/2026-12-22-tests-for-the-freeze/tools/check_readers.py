"""The predictions of the two readers beside the measured answers.  python3 -B check_readers.py"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; X = {r["name"]: r["today"]["linked-exact"] for f in ("set/EXPECTED.jsonl", "more/EXPECTED.jsonl", "results/readers/left-the-set.jsonl") for r in map(json.loads, open(ROOT / f, encoding="utf-8"))}; bad = 0; n = 0
for a in (1, 2):
    A = {r["d"]: r for r in map(json.loads, open(ROOT / ("results/readers/reader%d-answers.jsonl" % a), encoding="utf-8"))}
    for who, d, name in map(json.loads, open(ROOT / "results/readers/key.jsonl", encoding="utf-8")):
        if who != a: continue
        n += 1; w, g = X[name], A[d]; diff = {}
        if g["ending"] != w["ending"]: diff["ending"] = (g["ending"], w["ending"])
        elif w["ending"] == "report":
            r = dict(w["result"]); mine = {"category": g["category"], "cause": g["cause"], "locus": g["locus"], **(g.get("extras") or {})}
            if mine != r: diff["report"] = (mine, r)
        elif "W" in w:
            for k in ("W", "C", "paid", "events", "selected", "available", "result"):
                have, want = g.get(k), w.get(k)
                if k == "result" and w["ending"].startswith("stop"): continue
                if have != want: diff[k] = (have, want)
        bad += bool(diff); print("reader %d %s %-55s %s" % (a, d, name, "differs %s" % diff if diff else "same: " + w["ending"]))
print(n, "predictions,", bad, "differ")
