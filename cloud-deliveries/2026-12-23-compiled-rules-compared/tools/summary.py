"""python3 summary.py FILE.jsonl ...   for each happening: programs that had it, and how often in all."""
import collections, json, sys
R = [json.loads(x) for f in sys.argv[1:] for x in open(f)]
c, prog, kinds = collections.Counter(), collections.Counter(), collections.Counter()
for r in R:
    prog["evaluator exit %s" % r["exit"]] += 1
    for k, v in r.get("facts", {}).items():
        prog[k] += 1; c[k] += v if k != "frames" else 0
    if r["exit"]:
        prog["said: " + " ".join(r["said"].split()[:6])] += 1
    for mode, o, why in r["faults"]:
        kinds[("F1 " if "Admission shape" in why else "F2 " if "beyond a machine word" in why else "OTHER ") + mode + " " + o] += 1
print(len(R), "programs;", sum(bool(r["faults"]) for r in R), "differ;", sum(bool(r.get("matcher")) for r in R), "where our own matcher finds another first rule")
print("themes", dict(collections.Counter(r["theme"] for r in R)))
print("differences by kind, mode and observer", dict(kinds))
ch = collections.Counter(k for r in R for _, k, _ in r.get("chosen", [])); tr = collections.Counter(n for r in R for _, _, n in r.get("chosen", []))
print("rule chosen: count", dict(sorted(ch.items()))); print("heads tried: count", dict(sorted(tr.items())))
print("different streams", len({r["sha"] for r in R}), " frames at most", max(r.get("facts", {}).get("frames", 0) for r in R),
      " events: median", sorted(r.get("facts", {}).get("events", 0) for r in R)[len(R) // 2], "most", max(r.get("facts", {}).get("events", 0) for r in R),
      " jumps in one program at most", max(r.get("facts", {}).get("jump", 0) for r in R))
print("%-42s %8s %8s" % ("happening", "programs", "times"))
for k in sorted(prog):
    print("%-42s %8d %8d" % (k, prog[k], c[k]))
