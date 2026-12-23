"""python3 -B build.py REPOSITORY OUT [--probe] : the evaluator of a checkout, with OCaml 4.14, WITHOUT looking at the pins.
For a build with the pins on, use reference/ocaml/linux-quickstart.py of that checkout. This one is for faults and for the probe."""
import hashlib, pathlib, runpy, subprocess, sys

repo, out, probe = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(), "--probe" in sys.argv
src = repo / "reference/ocaml/src"
run = runpy.run_path(str(repo / "reference/ocaml/run.py"))


class Found(dict):
    """Each source bound to what it is."""
    def __missing__(self, p):
        b = (src / (("probe_switch_probe.ml" if probe else "probe_switch_regular.ml") if str(p) == "probe_switch.ml" else p)).read_bytes()
        return {"path": str(p), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


out.mkdir(parents=True)
run["stage_sources"](out, probe, Found())
(out / "compat.ml").write_text("""module List = struct include Stdlib.List
let find_index p l = let rec at k = function [] -> None | x :: r -> if p x then Some k else at (k+1) r in at 0 l
let filter_mapi f l = filter_map Fun.id (mapi f l)
end
""")
def compiler(*a):
    r = subprocess.run(["ocamlopt", "-w", "-a", *a], cwd=out, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[:2000])
compiler("-c", "compat.ml")
for m in run["MODULES"]:
    for f in (m + ".mli", m + ".ml"):
        if (out / f).exists(): compiler("-open", "Compat", "-c", f)
compiler("-o", "evaluator", "compat.cmx", *(m + ".cmx" for m in run["MODULES"]))
