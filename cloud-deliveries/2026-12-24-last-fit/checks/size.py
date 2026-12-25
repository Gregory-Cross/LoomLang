"""size.py E4RUN EVALUATOR first.json    a document of 8,000,000 bytes and one of a byte more, padded with spaces: the Lean reader beside the evaluator"""
import json, subprocess, sys, tempfile
run, ev, f = sys.argv[1:]; d = json.loads(open(f).read()); raw = json.dumps(d, separators=(",", ":")).encode(); bad = 0
for n in (8000000, 8000001):
    b = raw[:-1] + b" " * (n - len(raw)) + b"}"; assert len(b) == n
    with tempfile.NamedTemporaryFile() as t:
        t.write(b + b"\n"); t.flush(); p = subprocess.run([run, t.name], capture_output=True, text=True, stdin=open(t.name))
    q = subprocess.run([ev, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(n)], input=b, capture_output=True)
    lean = '"run"' in p.stdout; other = q.returncode == 0; bad += lean != other or lean != (n == 8000000); print(n, "Lean:", "runs" if lean else "refuses", p.stdout[:160].strip(), p.stderr[:100], "| evaluator:", "runs" if other else "refuses", q.stderr[:100])
print("alike" if not bad else "DIFFER"); sys.exit(bool(bad))
