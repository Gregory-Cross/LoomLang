"""runner_faults.py TREE : each new rule of the runner taken out once; its own tests must notice"""
import hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
src = Path(sys.argv[1]) / "compiler/m2/editions/E4/tests"
F = {"silent exit 2 is a refusal": ("if code == 2 and not out and not err.strip():", "if False:"), "no stop of the program's own is known": ("        if own: done[i]", "        if False: done[i]"), "a stop at another site counts": ('("kind", "event", "site", "visit", "activation")', '("kind", "event", "activation")'),
 "a stack guard counts anywhere": (' or cause == "stack guard" and stop["event"] != "call"', ""), "a result after the stop counts": ('["projection"].get("stop") != {"cause": cause}', '["projection"] is None'),
 "a wrong beginning is not looked at": ("startswith(out): continue", "startswith(b''): continue")}
def one(x):
    what, (a, b) = x
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "tests"; shutil.copytree(src, f); s = (f / "run.py").read_text(); assert s.count(a) == 1, what; (f / "run.py").write_text(s.replace(a, b))
        names = [l.split("  ")[1] for l in (f / "SHA256SUMS").read_text().splitlines()]; (f / "SHA256SUMS").write_text("".join("%s  %s\n" % (hashlib.sha256((f / n).read_bytes()).hexdigest(), n) for n in names))
        q = subprocess.run([sys.executable, "-B", str(f / "run_test.py")], capture_output=True, text=True); return what, q.returncode, [l[8:90] for l in q.stdout.splitlines() if l.startswith("FAILED")]
with ThreadPoolExecutor(3) as ex: r = list(ex.map(one, F.items()))
for what, code, said in r: print("noticed" if code == 1 and said else "NOT NOTICED", "|", what, "|", said)
sys.exit(any(not (c == 1 and s) for _, c, s in r))
