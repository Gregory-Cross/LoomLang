"""gate.py TREE SUBJECT_BUILD BASE_BUILD OCAML_ROOT : the tree's source gate on two staged probe builds of build_reference.py; writes the receipt that it asks for."""
import hashlib, json, subprocess, sys
from pathlib import Path
tree, sub, base, root = sys.argv[1:]
def stage(d):
    d = Path(d); n = sorted(p.name for p in d.iterdir() if p.suffix in (".ml", ".mli"))
    (d / "build.json").write_text(json.dumps(dict(profile="probe", source_inputs=[dict(path=x, bytes=(d / x).stat().st_size, sha256=hashlib.sha256((d / x).read_bytes()).hexdigest()) for x in n]))); return str(d)
p = subprocess.run([sys.executable, "-B", tree + "/reference/ocaml/tools/source-gate/source_gate.py", "--sources", stage(sub), "--base", stage(base), "--ocaml-root", root], capture_output=True, text=True)
d = json.loads(p.stdout or "{}"); print("exit", p.returncode, d.get("error", ""), "in scope", d.get("in_scope_count"), "open items", d.get("open_item_count"), p.stderr[-300:])
