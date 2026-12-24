"""gate.py TREE STAGED BASE|- OUT : the tree's own source gate, with OCaml 5.5.2. Writes the receipt with the bindings that it asks for."""
import hashlib, json, subprocess, sys, collections
from pathlib import Path
S = Path(__file__).resolve().parents[1]; tree, st, base, out = sys.argv[1:]
def stage(d):
    d = Path(d); names = sorted(p.name for p in d.iterdir() if p.suffix in (".ml", ".mli"))
    if not (d/"build.json").exists(): (d/"build.json").write_text(json.dumps(dict(profile="probe", source_inputs=[dict(path=n, bytes=(d/n).stat().st_size, sha256=hashlib.sha256((d/n).read_bytes()).hexdigest()) for n in names])))
    return str(d.resolve())
p = subprocess.run([sys.executable, "-B", str(Path(tree)/"reference/ocaml/tools/source-gate/source_gate.py"), "--sources", stage(st), *(["--base", stage(base)] if base != "-" else []), "--ocaml-root", str(S/"gt")], capture_output=True, text=True)
Path(out).write_text(p.stdout); d = json.loads(p.stdout or "{}")
print(Path(st).name, "against", Path(base).name, "exit", p.returncode, d.get("error", ""), "rows", len(d.get("findings", [])), "in scope", d.get("in_scope_count"), "open items", d.get("open_item_count"), p.stderr[-300:], flush=True)
