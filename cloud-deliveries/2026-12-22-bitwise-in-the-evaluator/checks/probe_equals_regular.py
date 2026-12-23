"""The probe build writes the same records and exits as the regular build. Usage: probe_equals_regular.py REGULAR PROBE STARTS.jsonl"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
def one(t):
    l, o = t; d = json.loads(l); b = l.encode()
    a = [subprocess.run([x, d["batch"] + "/" + d["start"], o, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60) for x in sys.argv[1:3]]
    return (a[0].returncode, a[0].stdout) == (a[1].returncode, a[1].stdout), a[1].stderr.count(b"\n")
jobs = [(l.strip(), o) for l in open(sys.argv[3], encoding="utf-8") for o in ("ordinary", "linked-exact")]
with ThreadPoolExecutor(4) as p: r = list(p.map(one, jobs))
bad = sum(not x for x, _ in r); print("runs", len(r), "different", bad, "observation lines of the probe", sum(n for _, n in r)); sys.exit(bool(bad))
