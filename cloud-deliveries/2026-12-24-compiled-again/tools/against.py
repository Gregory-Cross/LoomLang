"""python3 -B against.py LOGS_OF_0606 MY_PANEL.jsonl...: every complete stream that 0606 logged, beside mine."""
import glob, json, sys
mine = {}
for f in sys.argv[2:]:
    for l in open(f): r = json.loads(l); mine[r["id"], r["observer"]] = r
seen = {}
for f in sorted(glob.glob(sys.argv[1] + "/*.jsonl")):
    for l in open(f):
        r = json.loads(l); res = r.get("result")
        if type(res) is not dict: continue
        for side in ("reference", "compiled"):
            s = res.get(side)
            if s and s["exit"] == 0: seen.setdefault((r["id"], r.get("observer", "ordinary"), side), set()).add((s["sha"], s["bytes"], s["lines"]))
same = other = none = 0
for (i, o, side), values in sorted(seen.items()):
    m = mine.get((i, o))
    if not m: none += 1; print("not run here:", i, o, side); continue
    e = m["evaluator"]; ok = values == {(e["sha256"], e["bytes"], e["lines"])}
    same += ok; other += not ok
    if not ok: print("OTHER", i, o, side, values, e["sha256"], e["bytes"])
print("complete streams of 0606:", len(seen), "| same digest, bytes and lines here:", same, "| other:", other, "| not run here:", none)
