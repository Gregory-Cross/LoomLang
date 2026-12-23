"""Build evaluators with one planted fault each and show that the comparisons fail on them. usage: python3 -B plant.py"""
import os, pathlib, shutil, subprocess, sys
from common import *
P = {"root-descriptor-not-counted": ("if domain then note", "if false && domain then note"),
     "schedule-visit-zero-taken": ("if Nat.equal visit Nat.zero then fail", "if false && Nat.equal visit Nat.zero then fail"),
     "B14-not-through-let": ("| Let (_, body) -> check body", "| Let _ -> ()"),
     "disconnected-site-taken": ("if (((count) <> (expected))) then begin", "if false && (((count) <> (expected))) then begin"),
     "range-one-too-high": ("Nat.compare alternative choice.c_count >= 0", "Nat.compare alternative choice.c_count > 0")}
W = pathlib.Path(S) / "work-0231"; W.mkdir(exist_ok=True)
for name, (old, new) in P.items():
    out = W / name
    if out.exists(): shutil.rmtree(out)  # our own scratch
    b = subprocess.run([sys.executable, "-B", str(pathlib.Path(__file__).parent.parent / "reference-build/build_linux.py"), REPO, str(out), "--plant", old, new], capture_output=True, text=True)
    if b.returncode: print(name, "BUILD FAILED", b.stderr[-600:]); continue
    env = dict(os.environ, EVALUATOR=str(out / "evaluator"))
    for script in (["translate.py"], ["byte_cases.py"], ["ways.py"], ["fuzz.py", "7", "1500"]):
        r = subprocess.run([sys.executable, "-B", *script], capture_output=True, text=True, env=env, cwd=pathlib.Path(__file__).parent)
        t = r.stdout.splitlines(); line = next((x for x in t if x.startswith("documents")), t[-1] if t else r.stderr[-300:])
        print(name, "|", script[0], "|", line[-330:])
