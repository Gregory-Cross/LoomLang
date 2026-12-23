"""How large a system gets through the page's own run.py (8 MB, 8 s, 1 GiB)? usage: size5.py FOLDER SCRATCH EVALUATOR"""
import sys, json, subprocess, pathlib, random
from solve5 import certificate
tool, scr, ev = (pathlib.Path(x).resolve() for x in sys.argv[1:4]); scr.mkdir(exist_ok=True); R = random.Random(3)
def go(name, d, obs="linked-exact"):
    for f in scr.iterdir(): f.unlink()
    (scr/"i.json").write_text(json.dumps(d))
    a = subprocess.run([sys.executable, str(tool/"make-start.py"), "i.json", "s.json"], cwd=scr, capture_output=True, text=True); assert a.returncode == 0, a.stderr
    p = subprocess.run([sys.executable, str(tool/"run.py"), str(ev), "s.json", "r.jsonl", obs], cwd=scr, capture_output=True, text=True)
    r = json.load(open(scr/"r.jsonl.receipt.json"))
    ans = json.loads(p.stdout.splitlines()[0]).get("result") if p.returncode == 0 else p.stderr.strip()[:70]
    print("%-46s %-12s %8d bytes %5.2f s  %s" % (name, obs, r["record_bytes"], r["elapsed_seconds"], ans), flush=True)
def sysm(m, n, s, good):
    A = [[R.randint(-s, s) for _ in range(n)] for _ in range(m)]
    if good: x = [R.randint(-3, 3) for _ in range(n)]; b = [sum(p*q for p, q in zip(r, x)) for r in A]
    else: A[-1] = [x + y for x, y in zip(A[0], A[1])]; b = [R.randint(-s, s) for _ in range(m)]
    return {"A": A, "b": b, "certificate": certificate(A, b, n)}
for m in (2, 3, 4, 5, 6):
    for good in (True, False)[:1 if m == 2 else 2]: go("%dx%d, entries up to 9, %s" % (m, m, "solution" if good else "dependent row"), sysm(m, m, 9, good))
d = sysm(5, 5, 9, True); go("the 5x5 solution again, ordinary", d, "ordinary")
for v in (100, 300, 1000, 3000): go("one equation %dx = %d^2, x = %d" % (v, v, v), {"A": [[v]], "b": [v*v], "certificate": {"numerators": [v], "denominator": 1}})
H = {"A": [[1,1],[1,-1]], "b": [3, 0]}; go("x+y=3, x-y=0", {**H, "certificate": certificate(H["A"], H["b"], 2)})
