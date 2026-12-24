"""five.py : the faults that no short test saw, before all older kept tests that run compiled programs of a3b-pair or a4-pair with a call or rules."""
import json, os, shutil, subprocess, sys, types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
S = os.environ["S"]; T = Path(S)/"m"
sys.path[:0] = [str(T/"compiler/m2/development"), str(T/"compiler/m2/machine"), str(T/"compiler/m2")]
m = types.ModuleType("launcher"); m.LIMIT = 8000000; sys.modules["launcher"] = m; subprocess.CREATE_NO_WINDOW = 0
import a1_unmatched as U
NAMES = {"m1_records.c": "a1_records.c", "m1_runtime.c": "a1_runtime.c"}
ks = [9, 22, 35, 37, 38]; tests = [("a4_set", "--part", "1/2"), ("a4_set", "--part", "2/2"), ("a4_compared",), ("a1_rules", "--starts"), ("a1_jumps", "--starts"), ("e3_offer",), ("e3_gaps",)]
for i in ks:
    C = Path(S)/f"pl/f{i}"; shutil.rmtree(C, ignore_errors=True); C.mkdir(parents=True)
    subprocess.run(f"cp -r {T}/compiler {C}/ && mkdir -p {C}/reference && cp -r {T}/reference/ocaml {C}/reference/ && cp -r {T}/examples {C}/", shell=True, check=True)
    for f, a, b in U.TWINS[i][1]:
        p = C/"compiler/m2/runtime"/NAMES.get(f, f); t = p.read_text(encoding="utf-8"); assert t.count(a) == 1; p.write_text(t.replace(a, b), encoding="utf-8")
def one(job):
    i, t = job; C = Path(S)/f"pl/f{i}"; w = C/("w-"+"-".join(t).replace("/", "_")); w.mkdir()
    r = subprocess.run(["python3", "-B", S+"/me/linux/on_linux2.py", f"{C}/compiler/m2/development/{t[0]}.py", f"{w}/out", *t[1:]], capture_output=True, text=True, env=dict(os.environ, LOOM_TREE=str(C), LOOM_WORK=str(w)))
    print(json.dumps([i, U.TWINS[i][0], " ".join(t), r.returncode, (r.stdout+r.stderr).strip().split("\n")[-1][-160:]]), flush=True); shutil.rmtree(w)
with ThreadPoolExecutor(4) as pool: list(pool.map(one, [(i, t) for t in reversed(tests) for i in ks]))
