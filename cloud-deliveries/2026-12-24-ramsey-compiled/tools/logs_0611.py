"""Count A's logged offers again, from its logs alone. python3 logs_0611.py FOLDER_OF_0611"""
import json, sys, pathlib, collections
rows = [json.loads(l) for p in sorted(pathlib.Path(sys.argv[1], "logs").glob("panel-*.jsonl")) for l in open(p)]
rows = [r for r in rows if "status" in r]
print("rows", len(rows), "different (name, observer)", len({(r["name"], r["observer"]) for r in rows}), dict(collections.Counter(r["status"] for r in rows)))
g = collections.Counter(); odd = []
for r in rows:
    s = r.get("streams")
    if not s: g[r["status"], "no pair"] += 1; continue
    a, b = s["reference"], s["compiled"]
    whole = a["sha256"] == b["sha256"] and a["bytes"] == b["bytes"] == r["compared_bytes"] and not r["first_difference"] and a["exit"] == b["exit"]
    g[r["status"], a["status"], b["status"], "exits %s %s" % (a["exit"], b["exit"]), "whole and equal" if whole else "not"] += 1
for k, v in sorted(g.items(), key=str): print(v, *k)
