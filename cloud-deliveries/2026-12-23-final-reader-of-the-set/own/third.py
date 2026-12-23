"""The stranger's Go program and desk.py of the second review, asked for the final reader's documents. Prints where they differ from the stored answers."""
import sys, json, gzip, subprocess, re, collections, importlib.util
from pathlib import Path
T = Path("/tmp/w/fin/compiler/m2/editions/E3/tests"); c = collections.Counter()
rec = {(a, b): t for a, b, t in map(json.loads, gzip.decompress((T / "records.jsonl.gz").read_bytes()).decode().split("\n")[:-1])}
for r in map(json.loads, open(T / "expected.jsonl")):
    if not r["source"].startswith("final reader") and "G21" not in r["name"]: continue
    raw = (T / "documents" / (r["name"] + ".json")).read_bytes()[:-1]
    for o, e in r["answers"].items():
        try: d = json.loads(raw); key = d["batch"] + "/" + d["start"]
        except Exception: key = "x/x"
        g = subprocess.run(["/tmp/w/go/stranger", key, o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
        ok = g.returncode == e["exit"] and (g.stdout.decode() == rec[r["name"], o] if e["exit"] == 0 else not g.stdout)
        c[ok] += 1
        if not ok and o == "ordinary": print(r["name"], g.returncode, e["exit"], e["ending"], g.stderr.decode()[:160], "record differs" if g.returncode == e["exit"] == 0 else "")
print(c)
