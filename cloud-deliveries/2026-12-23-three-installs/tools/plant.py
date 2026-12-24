"""plant.py BUILD NEW FILE OLD NEW_TEXT: a fault in the staged sources of a build of linux-quickstart.py, compiled again there."""
import runpy, shutil, subprocess, sys
from pathlib import Path
b, n, f, a, z = sys.argv[1:]; n = Path(n); shutil.copytree(b, n); s = (n / f).read_text(); assert s.count(a) == 1, s.count(a); (n / f).write_text(s.replace(a, z))
M = "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
for m in M:
    for x in ("mli", "ml"):
        if (n / f"{m}.{x}").exists(): subprocess.run(["ocamlopt", "-w", "-a", "-open", "Compat", "-c", f"{m}.{x}"], cwd=n, check=True)
subprocess.run(["ocamlopt", "-o", "evaluator", "compat.cmx", *(m + ".cmx" for m in M)], cwd=n, check=True)
