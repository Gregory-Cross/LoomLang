"""build_author_faults.py REFDIR DELIVERY OUTDIR : builds the author's 185 faults again from the three MUTATIONS files (data only; none of the author's scripts is used)."""
import json, shutil, subprocess, sys
from pathlib import Path
ref, D, out = map(Path, sys.argv[1:4]); out.mkdir(exist_ok=True)
lines = (ref/"program.ml").read_text().split("\n")
w = out/"w"; shutil.copytree(ref, w)
units = "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
for f in ("MUTATIONS.json", "SUPPLEMENT-MUTATIONS.json", "UNIT-MUTATIONS.json"):
    for m in json.load(open(D/f)):
        t = list(lines)
        for e in m["edits"]:
            i, n = e["line"] - 1, e["old"].count("\n") + 1
            s = "\n".join(t[i:i+n]); assert s.count(e["old"]) == 1, m["id"]
            t[i:i+n] = [s.replace(e["old"], e["new"])] + [""] * (n - 1) if n > 1 else [s.replace(e["old"], e["new"])]
        (w/"program.ml").write_text("\n".join(t))
        for u in ("program", "admission", "driver"): subprocess.run(["ocamlopt","-open","Compat","-w","-a","-c",u+".ml"], cwd=w, check=True)
        subprocess.run(["ocamlopt","-o",str((out/m["id"]).resolve()),"compat.cmx"]+[u+".cmx" for u in units], cwd=w, check=True)
shutil.rmtree(w); print(len(list(out.iterdir())), "built")
