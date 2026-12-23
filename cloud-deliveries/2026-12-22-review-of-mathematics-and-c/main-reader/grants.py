"""Main reader's own runs: a start document with a chosen grant; prints ending, events, work, construction, result.
usage: python3 -I grants.py EVALUATOR START.json W C [observer]   ('-' leaves the axis out; 'keep' keeps the grant)"""
import json, subprocess, sys
exe, f, w, c = sys.argv[1:5]; obs = sys.argv[5] if len(sys.argv) > 5 else "ordinary"
d = json.load(open(f, encoding="utf-8"))
if w != "keep": d["grant"] = {k: int(v) for k, v in (("W", w), ("C", c)) if v != "-"}
raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
p = subprocess.Popen([exe, d["batch"] + "/" + d["start"], obs, "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
p.stdin.write(raw); p.stdin.close()
n = size = paid = 0; last = b""
for line in p.stdout:
    n += 1; size += len(line); last = line
err = p.stderr.read().decode(); code = p.wait()
print("grant", d["grant"], obs, "exit", code, "rows", n, "bytes", size, err[:200]); print("  last:", (lambda t: t[:300] + " ... " + t[-260:])(last.decode()))
