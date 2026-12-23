"""meet_starts.py FOLDER FAULTS.jsonl WORK OUT.jsonl: every document of FOLDER, both observers, against each planted evaluator.
The answer (exit, output, message) of the unchanged evaluator stands as the right one; it is judged elsewhere. A child has 20 s."""
import hashlib, json, subprocess, sys, concurrent.futures as cf
from pathlib import Path
D, F, W, O = map(Path, sys.argv[1:5])
docs = {p.stem: p.read_bytes().rstrip(b"\n") for p in sorted(D.glob("*.json"))}
rows = [r for r in map(json.loads, F.read_text().splitlines()) if r["side"] == "evaluator"]
def ask(ref, raw, ob):
    d = json.loads(raw)
    try: p = subprocess.run([ref, d["batch"] + "/" + d["start"], ob, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=20)
    except subprocess.TimeoutExpired: return "late"
    return p.returncode, hashlib.sha256(p.stdout).hexdigest(), p.stderr
def all_of(id): return {(n, o): ask(str(W / "ev" / id / "ref"), raw, o) for n, raw in docs.items() for o in ("ordinary", "linked-exact")}
right = all_of("none"); again = all_of("none"); assert right == again
print(len(docs), "documents; exits of the unchanged evaluator:", {c: sum(v[0] == c for v in right.values()) for c in {v[0] for v in right.values()}})
def one(r):
    got = all_of(r["id"]); return dict(id=r["id"], failed=sorted({n for (n, o), v in got.items() if v != right[n, o]}))
with cf.ThreadPoolExecutor(4) as pool, O.open("w") as out:
    for x in pool.map(one, rows): out.write(json.dumps(x) + "\n")
