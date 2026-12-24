"""older.py TREE K/N : each fault of a1_unmatched.py in a copy of TREE, before the eyes of the tests that were there before it:
edition 4's set (its documents with an unmatched call), edition 3's set compiled (its twelve), e3_offer's one, as far as they build an image."""
import json, os, shutil, subprocess, sys, types, re
from pathlib import Path
S = os.environ["S"]; T = Path(sys.argv[1]); k, n = map(int, sys.argv[2].split("/"))
sys.path[:0] = [str(T/"compiler/m2/development"), str(T/"compiler/m2/machine"), str(T/"compiler/m2")]
m = types.ModuleType("launcher"); m.LIMIT = 8000000; sys.modules["launcher"] = m; subprocess.CREATE_NO_WINDOW = 0
import a1_unmatched as U
E3 = [x for x, r in json.loads((T/"compiler/m2/editions/E3/tests/compiled.json").read_text())["not_run"].items() if r["kind"] == "rules"]
NAMES = {"m1_records.c": "a1_records.c", "m1_runtime.c": "a1_runtime.c"}
for i, (name, edits, *_ , code, err, output, say) in enumerate(U.TWINS):
    if i < int(os.environ.get("FROM", 0)) or i % n != k or output == "same" and code == 0 and say == {}: continue
    C = Path(S)/f"pl/{i}"; shutil.rmtree(C, ignore_errors=True); C.mkdir(parents=True)
    subprocess.run(f"cp -r {T}/compiler {C}/ && mkdir -p {C}/reference && cp -r {T}/reference/ocaml {C}/reference/", shell=True, check=True)
    for f, a, b in edits:
        p = C/"compiler/m2/runtime"/NAMES.get(f, f); t = p.read_text(encoding="utf-8"); assert t.count(a) == 1, (name, t.count(a)); p.write_text(t.replace(a, b), encoding="utf-8")
    env = dict(os.environ, LOOM_TREE=str(C), LOOM_WORK=str(C/"w")); (C/"w").mkdir(); seen = []
    for only in ("unmatched", ):
        r = subprocess.run(["python3", "-B", S+"/me/linux/on_linux2.py", f"{C}/compiler/m2/development/a4_set.py", f"{C}/o-{only}", "--only", only], capture_output=True, text=True, env=env)
        seen.append("E4 set " + ("SEES" if r.returncode else "passes"))
    run = str(C/"compiler/m2/editions/E3/tests/run.py")
    d = re.search("[0-9a-f]{64}", subprocess.run(["python3", "-I", "-B", run, "digest", str(C)], capture_output=True, text=True).stdout)[0]
    r = subprocess.run(["python3", "-I", "-B", run, "compiled", str(C), d, *E3], capture_output=True, text=True)
    f = re.search(r"(\d+) failed", r.stdout); seen.append("E3 set " + (f"SEES ({f[1]} of 12)" if f and int(f[1]) else "passes" if f else "SEES: " + r.stdout[-100:] + r.stderr[-100:]))
    print(json.dumps([i, name, seen]), flush=True); shutil.rmtree(C)
