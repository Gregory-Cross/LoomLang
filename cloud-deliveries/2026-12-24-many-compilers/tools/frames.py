#!/usr/bin/env python3
"""python3 frames.py RESULT_FOLDER: for each compiler and level, the reported frame less the frame in the machine code, by how many functions. And what linux-compile.py as it was would say."""
import collections, glob, json, sys
for f in sorted(glob.glob(sys.argv[1] + "/*.jsonl")):
    off, lost, kinds, big, n = collections.Counter(), 0, collections.Counter(), 0, 0
    for l in open(f):
        r = json.loads(l)
        if "su" not in r: continue
        n += 1; lost += bool(r.get("asked")); big = max([big, *(v[0] or v[1] or 0 for v in r["su"].values())])
        for name, (a, b) in r["su"].items(): off["no report" if a is None else "no code" if b is None else a - b] += 1
        kinds.update(x[2] for x in r.get("dyn", []))
    print(f.split("/")[-1][:-6], n, "builds; report less code:", dict(off), "| builds with a function missing in the report:", lost, "| largest", big, "| not static:", dict(kinds))
