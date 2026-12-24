"""streams.py TREE EVALUATOR : the rows of a4_ends.json for calls..., from the evaluator alone: its stream for a stop ordered at d.c 64 under the hold, with the start's own schedule in the lines"""
import sys, json, subprocess, hashlib
from pathlib import Path
T, EV = sys.argv[1:]; sys.path.insert(0, T + "/compiler/m2/development"); sys.argv = ["x"]; sys.path[:0] = [T + "/compiler/m2/machine", T + "/compiler/m2"]
import ast, re
src = Path(T, "compiler/m2/development/a4_ends.py").read_text().split("\nSTARTS = ")[0]
src = src.replace("import a1_compare\nimport a1_emit\nimport a1_offer\n", "").replace('KEPT = json', 'KEPT = None and json'); src = src.replace("Path(__file__)", "Path(%r)" % (T + "/compiler/m2/development/a4_ends.py"))
g = {}; exec(src, g)
dump = lambda v: json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
rows = ""
for d, limit in g["starts"]():
    if not d["start"].startswith("calls"): continue
    own = d["context"]["schedule"]; there = dict(selection=["d", "c", 64], after="hold", cause="stack guard"); d["context"]["schedule"] = there; row = {}
    raw = (dump(d) + "\n").encode()
    for o in ("ordinary", "linked-exact"):
        r = subprocess.run([EV, "ENDS/" + d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True); assert r.returncode == 0, r.stderr
        a, b = ('"schedule":' + dump(there)).encode(), ('"schedule":' + dump(own)).encode(); assert a in r.stdout
        out = r.stdout.replace(a, b); row[o] = [3 if limit else 0, out.count(b"\n"), hashlib.sha256(out).hexdigest()]
    rows += '"%s":%s,\n' % (d["start"], json.dumps(row, separators=(",", ":")))
print(rows, end="")
