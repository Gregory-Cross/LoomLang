"""The drawn starts of drawn.py: the second writer's record against the evaluator's, byte for byte."""
import json, subprocess, sys
S, v, k, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); sys.path.insert(0, S+"/second/writer"); sys.dont_write_bytecode = True
import writer as W
ch = dict(W.CHOICES, variant=v); OBS = ("ordinary", "linked-exact"); eq = bad = silent = 0
for i, l in enumerate(open(f"{S}/log/starts-{v}.jsonl", encoding="utf-8")):
    if i % n != k: continue
    d = json.loads(l); o = OBS[i//n % 2]; raw = l.encode()
    p = subprocess.run([f"{S}/evaluator-{v}/evaluator", d["batch"]+"/"+d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True)
    try: c, t, _ = W.write(l, o, ch)
    except W.Silent: silent += 1; continue
    if (c, t.encode()) == (p.returncode, p.stdout): eq += 1
    else: bad += 1; print("DIFFERENT", d["start"], o)
print(v, "equal", eq, "different", bad, "no rule", silent)
