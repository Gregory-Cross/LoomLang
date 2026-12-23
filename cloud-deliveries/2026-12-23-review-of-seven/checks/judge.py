"""judge.py EVALUATOR STARTS.jsonl EXPECTED.jsonl : whole records, byte for byte. A line of EXPECTED: {start, observer, record}."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ev, st, ex = sys.argv[1:4]
docs = {json.loads(l)["start"]: l.rstrip("\n").encode() for l in open(st, encoding="utf-8")}
def walk(a, b, at=""):
    if type(a) != type(b): return [(at, a, b)]
    if isinstance(a, dict): return [d for k in sorted({*a, *b}) for d in (walk(a[k], b[k], at + "/" + k) if k in a and k in b else [(at + "/" + k, a.get(k, "ABSENT"), b.get(k, "ABSENT"))])]
    if isinstance(a, list) and len(a) == len(b): return [d for n, (x, y) in enumerate(zip(a, b)) for d in walk(x, y, at + "/%d" % n)]
    return [] if a == b else [(at, a, b)]
def one(e):
    d = docs[e["start"]]; key = json.loads(d)["batch"] + "/" + e["start"]
    p = subprocess.run([ev, key, e["observer"], "program-stdin", str(len(d))], input=d, capture_output=True, timeout=60)
    if p.returncode == e.get("exit", 0) and p.stdout.decode() == e["record"]: return None
    g, w = p.stdout.decode().splitlines(), e["record"].splitlines()
    diffs = [(n, *t) for n, (x, y) in enumerate(zip(w, g)) for t in walk(json.loads(x), json.loads(y))]
    return e["start"], e["observer"], p.returncode, len(w), len(g), p.stderr.decode()[:200], diffs[:3]
E = [json.loads(l) for l in open(ex, encoding="utf-8")]
with ThreadPoolExecutor(4) as t: bad = [r for r in t.map(one, E) if r]
print("records", len(E), "different", len(bad))
for b in bad[:12]: print(b)
sys.exit(bool(bad))
