"""The ten planted changes of check.py on the two new programs, against the authors' own checks:
does the folder still build, and does the authors' statement file (A: checks/ProthStatements.lean of 0595, B: none
beyond its examples, which are part of the build) notice? Run from reference/lean/E4-shelf after a build:
    python3 plant.py AUTHOR_STATEMENTS_LEAN"""
import importlib.util, re, shutil, subprocess, sys, tempfile, os
from pathlib import Path
here = Path.cwd()
spec = importlib.util.spec_from_file_location("check", here / "checks/check.py"); ck = importlib.util.module_from_spec(spec); spec.loader.exec_module(ck)
author = Path(sys.argv[1]).read_text(encoding="utf-8").replace("prothYes", "prothRun")   # the one name that was changed
env = {**os.environ, "LEAN_NUM_THREADS": "1"}
for title, file, old, new, *more in ck.FAULTS:
    if not title.startswith(("Proth:", "Equations:")) or (len(sys.argv) > 2 and sys.argv[2] not in title): continue
    with tempfile.TemporaryDirectory() as t:
        place = ck.copy(Path(t), True)
        for change in (old if isinstance(old, list) else [(old, new)]):
            g, o, n = (file, *change) if len(change) == 2 else change
            f = place / g; body = f.read_text(encoding="utf-8")
            f.write_text(body + n if o is None else body.replace(o, n), encoding="utf-8")
        if more:
            f = place / file; f.write_text(f.read_text(encoding="utf-8") + "".join(more), encoding="utf-8")
        b = subprocess.run(["lake", "build", "Shelf4"], cwd=place, capture_output=True, text=True, env=env)
        built = b.returncode == 0
        seen = "-"
        if built and title.startswith("Proth:"):
            (place / "Statements.lean").write_text(author, encoding="utf-8")
            r = subprocess.run(["lake", "env", "lean", "Statements.lean"], cwd=place, capture_output=True, text=True, env=env)
            seen = "noticed" if r.returncode else "NOT NOTICED"
        elif built:
            seen = "NOT NOTICED"
        err = "" if built else [l for l in b.stdout.splitlines() if "error" in l][:1]
        print(f"{title} | builds: {'yes' if built else 'NO'} | authors' check: {seen} {err}", flush=True)
