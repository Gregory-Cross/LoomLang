"""Real programs: the largest start documents in a folder (JSON files that are one start or a list), by number of written sites.
usage: real.py FOLDER ROUNDS IMAGE...     wall ms of a whole run, lowest of ROUNDS, images taking turns"""
import json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import compare
found = {}
for root, _, fs in os.walk(sys.argv[1]):
    for f in fs:
        p = os.path.join(root, f)
        if not f.endswith(".json") or os.path.getsize(p) > 4e6: continue
        try: j = json.load(open(p))
        except (ValueError, UnicodeDecodeError): continue
        for d in j if isinstance(j, list) else [j]:
            if isinstance(d, dict) and isinstance(d.get("program"), dict) and isinstance(d["program"].get("definitions"), dict) and "grant" in d:
                try: n = sum(len(x["sites"]) for x in d["program"]["definitions"].values()); m = max(len(x["sites"]) for x in d["program"]["definitions"].values())
                except (KeyError, TypeError): continue
                b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(); found.setdefault((n, m, len(d["program"]["definitions"])), (f, b))
print(len(found), "different shapes; the ten with most sites"); print("sites, most in one definition, definitions |", *(Path(i).name for i in sys.argv[3:]))
for k in sorted(found, reverse=True)[:10]:
    f, b = found[k]; best = {}; outs = set()
    for _ in range(int(sys.argv[2])):
        for i in sys.argv[3:]: t = time.perf_counter(); g = compare.run(i, b, "ordinary"); t = time.perf_counter() - t; best[i] = min(best.get(i, 9e9), t * 1000); outs.add(g)
    print(*k, "|", *("%.1f" % best[i] for i in sys.argv[3:]), "| exit", g[0], "%d bytes out" % len(g[1]), f, "" if len(outs) == 1 else "RECORDS DIFFER")
