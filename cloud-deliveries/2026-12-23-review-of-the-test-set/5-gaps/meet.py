"""meet.py SET FAULTS.jsonl WORK OUT.jsonl [ID...]: SET/run.py, rule decided, against each planted program. Writes which documents fail."""
import json, os, re, subprocess, sys, concurrent.futures as cf
from pathlib import Path
SET, F, W, O = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
rows = [json.loads(x) for x in F.read_text().splitlines() if x.strip()]
rows = [dict(id="none", side=s) for s in sorted({r["side"] for r in rows})] + rows
if sys.argv[5:]: rows = [r for r in rows if r["id"] in sys.argv[5:]]
def one(r):
    e = r["side"] == "evaluator"
    p = subprocess.run([sys.executable, "-B", SET + "/run.py", r["side"], str(W / ("ev/%s/ref" % r["id"] if e else "co/%s" % r["id"])), "-", "decided"], capture_output=True, text=True, timeout=900)
    names = sorted(set(re.findall(r"^FAILED (\S+), ", p.stdout, re.M)))
    return dict(id=r["id"], side=r["side"], exit=p.returncode, failed=names, last=p.stdout.strip().split("\n")[-2:] if p.returncode not in (1, 3) or not names else [])
with cf.ThreadPoolExecutor(3) as pool, O.open("w") as out:
    for x in pool.map(one, rows):
        out.write(json.dumps(x) + "\n"); print(x["id"], x["side"], "exit", x["exit"], len(x["failed"]), " ".join(x["failed"][:4]), *x["last"][:1], flush=True)
