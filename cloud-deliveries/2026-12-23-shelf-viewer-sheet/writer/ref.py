"""ref.py EVALUATOR CASES OUT: what the reference evaluator says of each document, observer ordinary."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
def one(line):
    c = json.loads(line); raw = c["doc"].encode("utf-8", "surrogatepass")
    try:
        d = json.loads(raw); key = d.get("fixture_key") or "%s/%s" % (d["batch"], d["start"])
        if "reading" in d: key += "/%s" % d["reading"]
        key = str(key)
    except (ValueError, KeyError, TypeError, AttributeError): key = "B2/T01"
    try: p = subprocess.run([sys.argv[1], key, "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=3)
    except subprocess.TimeoutExpired: return dict(id=c["id"], code=None, text="still running after 3 s, so it was taken in")
    return dict(id=c["id"], code=p.returncode, text=(p.stderr or p.stdout[-200:]).decode("utf-8", "replace").strip())
with ThreadPoolExecutor(2) as pool, open(sys.argv[3], "w") as g:
    for r in pool.map(one, open(sys.argv[2], encoding="utf-8")): g.write(json.dumps(r) + "\n")
