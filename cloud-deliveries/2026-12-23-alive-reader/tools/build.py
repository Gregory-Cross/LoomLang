"""build.py REPO OUT [--locked] : compiles reference/ocaml/src of a checkout with this machine's ocamlopt (4.14). It uses
the project's own staging (run.stage_sources). --locked keeps the pins of run.py, so a wrong pin refuses the build;
without it each file is taken as it is. The two List functions that OCaml 4.14 lacks are supplied in front."""
import hashlib, subprocess, sys, importlib.util
from pathlib import Path
sys.dont_write_bytecode = True
repo, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
spec = importlib.util.spec_from_file_location("ocaml_run", repo / "reference/ocaml/run.py")
R = importlib.util.module_from_spec(spec); sys.path.insert(0, str(repo / "reference/ocaml")); spec.loader.exec_module(R)
class AsIs(dict):
    def __missing__(s, p):
        b = (repo / "reference/ocaml/src" / ("probe_switch_regular.ml" if str(p) == "probe_switch.ml" else str(p))).read_bytes()
        return dict(path=str(p), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
out.mkdir(parents=True)
prof = "probe" if "--probe" in sys.argv else "regular"
if "--locked" in sys.argv:
    locks = R.lock_entries(R.SOURCE_LOCK + R.SWITCH_LOCKS[prof], 18); want = dict(locks)
    want.update({Path(n): R.expected_binding(n, b) for n, b in (R.PROBE_SOURCES if prof == "probe" else R.REGULAR_SOURCES).items()})
    names = R.stage_sources(out, prof == "probe", locks)
    off = [n for n in names if R.binding(out / n, n) != want[Path(n)]]
    if off or len(names) != len(want): sys.exit("pins refuse " + str(off))
    print(len(names), "staged sources equal their pins")
else: R.stage_sources(out, prof == "probe", AsIs())
(out / "early.ml").write_text("""module List = struct include Stdlib.List
let filter_mapi f l = filter_map Fun.id (mapi f l)
let find_index p l = let rec at i = function [] -> None | x :: t -> if p x then Some i else at (i + 1) t in at 0 l
end
""")
todo = ["early.ml"] + [n for m in R.MODULES for n in (m + ".mli", m + ".ml") if (out / n).exists()]
for n in todo:
    c = subprocess.run(["ocamlopt", "-w", "-a", "-c"] + ([] if n == "early.ml" else ["-open", "Early"]) + [n], cwd=out, capture_output=True, text=True)
    if c.returncode: sys.exit(n + "\n" + c.stderr[:3000])
subprocess.run(["ocamlopt", "-o", "evaluator"] + [n[:-3] + ".cmx" for n in todo if n.endswith(".ml")], cwd=out, check=True)
print(out.name, "program.ml", hashlib.sha256((repo / "reference/ocaml/src/program.ml").read_bytes()).hexdigest()[:16])
