"""Any start of reference/ocaml/*.json with a self call that needs an earlier rule than the one before it? Bound: each start found once, linked-exact.
usage: python3 -B scan_rules.py REPOSITORY"""
import glob, json, sys
from concurrent.futures import ThreadPoolExecutor
from common import *
found = {}
def walk(x):
    if isinstance(x, dict):
        if {"program", "pool", "grant", "batch", "start"} <= set(x):
            if isinstance(x["program"], dict) and any("rules" in f for f in x["program"].get("definitions", {}).values()): found[json.dumps(x, ensure_ascii=False)] = x
        else:
            for v in x.values(): walk(v)
    elif isinstance(x, list):
        for v in x: walk(v)
for f in glob.glob(sys.argv[1] + "/reference/ocaml/*.json"): walk(json.load(open(f, encoding="utf-8")))
def one(d):
    import subprocess
    raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    key = d.get("fixture_key") or d["batch"] + "/" + d["start"]
    if d.get("reading"): key += "/" + d["reading"]
    r = subprocess.run([str(EXE), key, "linked-exact", "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
    seq = [(x["definition"] == x["target"], x["selected"]["rule"]) for x in map(json.loads, r.stdout.splitlines()) if x.get("transition") == "rule-selection" and "selected" in x]
    return r.returncode, len(seq), any(b[0] and b[1] < a[1] for a, b in zip(seq, seq[1:]))
with ThreadPoolExecutor(4) as ex: out = list(ex.map(one, found.values()))
print("starts with rules", len(found), "exit 0:", sum(o[0] == 0 for o in out), "with a selected rule:", sum(o[1] > 0 for o in out), "back to an earlier rule:", [d["start"] for d, o in zip(found.values(), out) if o[2]])
