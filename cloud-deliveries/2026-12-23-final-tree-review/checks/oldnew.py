"""oldnew.py OLD NEW K N : every kept start, evaluator of main against the new one, both observers: exit, record and words."""
import collections, json, subprocess, sys
old, new, k, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); c = collections.Counter(); slow=[]
def run(ev, key, o, raw):
    try: p = subprocess.run([ev, key, o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=4); return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired: return "time"
for i, line in enumerate(open("starts.jsonl", encoding="utf-8")):
    if i % n != k: continue
    where, t = json.loads(line); d = json.loads(t); raw = t.encode() + b"\n"; key = d.get("fixture_key") or "%s/%s" % (d["batch"], d["start"])
    if "reading" in d: key += "/" + str(d["reading"])
    try: prof = d["context"]["descriptors"]["profile"]
    except Exception: prof = "?"
    for o in ("ordinary", "linked-exact"):
        a = run(old, key, o, raw); b = run(new, key, o, raw)
        if "time" in (a, b): c["slower than 4 s, not judged"] += 1; slow.append(d["start"]); continue
        c[("equal exit %d" % a[0]) if a == b else "DIFFERENT"] += 1; c["profile " + str(prof)] += 1
        if a != b: print(where, d["start"], o, prof, a[0], b[0], a[2][:100], b[2][:100])
print("TOTAL", dict(c), slow)
