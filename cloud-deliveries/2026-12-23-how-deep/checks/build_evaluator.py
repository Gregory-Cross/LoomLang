"""Build the regular reference evaluator on Linux.  LOOM_REPO=COPY python3 build_evaluator.py OUT [OCAML_MODULE=EDITED_FILE]
The runner's own staging (reference/ocaml/run.py, stage_sources) makes the sources and its own locks check them. Only the compiler differs:
the system's ocamlopt in place of the pinned Windows one. So the image can't have the pinned hash; its records are what is compared."""
import os, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
REPO = Path(os.environ["LOOM_REPO"])
sys.path.insert(0, str(REPO / "reference/ocaml"))
import run as R

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
locks = R.lock_entries(R.SOURCE_LOCK + R.SWITCH_LOCKS["regular"], 18)
names = R.stage_sources(out, False, locks.copy())
want = dict((str(k), v) for k, v in locks.items())
for n, b in R.REGULAR_SOURCES.items():
    want[n] = R.expected_binding(n, b)
for n in names:
    assert R.binding(out / n, n) == want[n], n
for swap in sys.argv[2:]:
    n, f = swap.split("="); (out / n).write_bytes(Path(f).read_bytes())
# Ubuntu's OCaml is 4.14. The evaluator uses functions of List that came with 5.1. Their definitions from the manual, opened for every unit:
(out / "compat.ml").write_text("""module List = struct
  include Stdlib.List
  let find_index p l =
    let rec go i = function [] -> None | x :: r -> if p x then Some i else go (i + 1) r in
    go 0 l
  let filter_mapi f l =
    let rec go i = function [] -> [] | x :: r -> (match f i x with None -> go (i + 1) r | Some y -> y :: go (i + 1) r) in
    go 0 l
end
""")
subprocess.run(["ocamlopt", "-c", "compat.ml"], cwd=out, check=True)
files = []
for m in R.MODULES:
    files += [m + ".mli"] * (m in R.INTERFACES) + [m + ".ml"]
subprocess.run(["ocamlopt", "-open", "Compat", "-o", "evaluator", "compat.cmx", *files], cwd=out, check=True)
print(out / "evaluator", len(names), "sources with the locked hashes")
