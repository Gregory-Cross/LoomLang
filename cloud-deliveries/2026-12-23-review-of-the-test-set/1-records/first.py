"""python3 -B first.py DOCUMENTS OUT : facts of every document under both observers (page only, no record shapes)"""
import sys, os, json
from account import *
D, OUT = sys.argv[1:3]
with open(OUT, "w") as f:
    for n in sorted(os.listdir(D)):
        raw = open(os.path.join(D, n), "rb").read()
        raw = raw[:-1] if raw.endswith(b"\n") else raw
        for ob in ("ordinary", "linked-exact"):
            f.write(json.dumps(dict(name=n[:-5], observer=ob, **answer(raw, ob)), ensure_ascii=False) + "\n")
