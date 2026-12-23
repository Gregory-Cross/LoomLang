"""python3 -B summary.py SCRATCH : the tables of REVIEW.md from the raw rows."""
import collections, json, sys
from pathlib import Path
S = Path(sys.argv[1]); C = collections.Counter
R = [json.loads(l) for v in ("old", "new") for p in ("edges", "panel") for l in open(S / ("frames-%s-%s.jsonl" % (v, p)))]
F = [r for r in R if "su" in r]; conf = list(dict.fromkeys(r["config"] for r in F)); at = {(r["v"], r["fam"], r["a"][0], r["config"]): r["su"]["root"] for r in F if len(r["a"]) == 1}
print("designs x compilers", len(F), "functions", sum(len(r["su"]) for r in F)); show = [("flat", 2), ("flat", 1000), ("calls", 2), ("calls", 1000), ("subject", 79), ("subject", 80), ("unequal", 157), ("unequal", 158)]
print("\n| root frame, old / new | " + " | ".join("%s-%d" % x for x in show) + " |\n|" + "---|" * (len(show) + 1))
for c in conf: print("| %s | " % c + " | ".join("%s / %s" % tuple(at.get((v, *x, c), "-") for v in ("old", "new")) for x in show) + " |")
E_ = {(r["edge"], r["v"], r["config"]): "%s/%s" % (r["largest"], r["refused"] or "none") for r in R if "edge" in r}; col = [("flat", "old"), ("calls", "old"), ("subject", "old"), ("unequal", "old"), ("calls", "new"), ("subject", "new"), ("unequal", "new")]
print("\n| largest pass / first refused | " + " | ".join("%s %s" % x for x in col) + " |\n|" + "---|" * (len(col) + 1))
for c in conf: print("| %s | " % c + " | ".join(E_.get((*x, c), "-") for x in col) + " |")
print("\ncode minus .su, per compiler:"); [print("  ", c, dict(C(r["code"][f] - r["su"][f] for r in F if r["config"] == c for f in r["su"]))) for c in conf]
print("unread code:", C(n for r in F for n in r["notes"]))
print("root without a call: .su minus round_up16(24*cells+128):"); up = lambda n: (n + 15) // 16 * 16
name = lambda r: next(iter(r["cells"].values()))
for c in conf: print("  ", c, dict(C(r["su"]["root"] - up(24 * name(r) + 128) for r in F if r["config"] == c and r["fam"] in ("flat", "subject", "unequal"))), "| minus the frozen round_up16(24*cells+152):", dict(C(r["su"]["root"] - up(24 * name(r) + 152) for r in F if r["config"] == c and r["fam"] in ("flat", "subject", "unequal"))))
r = [json.loads(l) for l in open(S / "runs.jsonl")]; print("\nruns", len(r), "ending and equal to the evaluator", dict(C((x["ending"], x["equal"]) for x in r)), "| images with marks print the same:", all(x["marked_equal"] for x in r))
for c in dict.fromkeys(x["config"] for x in r):
    y = [x for x in r if x["config"] == c and x["generated"] is not None]
    print("  ", c, "depth of generated code minus B:", dict(C(x["generated"] - x["B"] if x["generated"] >= x["B"] else "less" for x in y)), "| above the code's own number:", sum(x["generated"] > x["codeB"] for x in y), "| helpers below it, most:", max(x["below_root"] - x["generated"] for x in y), "| largest B", max(x["B"] for x in y), "| whole process from main:", max(x["whole"] for x in y))
s = {(x["v"], x["design"], x["config"], x["take"], x["observer"]): x["sha"] for x in r}; b = [(s[k], s[("new", *k[1:])]) for k in s if k[0] == "old" and ("new", *k[1:]) in s]; print("old and new program of the same design:", len(b), "runs, equal stdout:", sum(x == y for x, y in b))
print("1000 branches:"); [print("  ", x["design"], x["config"], x["take"], x["observer"], "B", x["B"], "bytes", x["bytes"], x["sha"], x["ending"], "equal" if x["equal"] else "DIFFERS", "" if x["admitted"] else "(not admitted with this compiler)") for x in r if x["design"].endswith("1000")]
