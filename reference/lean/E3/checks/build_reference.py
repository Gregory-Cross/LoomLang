"""Build the reference evaluator from reference/ocaml on Linux, outside the repository.

Usage: build_reference.py OUTPUT_DIR   (ocamlopt 4.14 or later on PATH)
The sources are staged by the repository's own run.py and compared with its lock. The recorded toolchain
is OCaml 5.5 on Windows; on an older OCaml the two missing library functions are supplied in a module of
its own. The executable is therefore not the recorded image."""
import subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "reference/ocaml"))
import run

SHIM = """module List = struct
  include Stdlib.List
  let filter_mapi f l =
    let rec go n acc = function
      | [] -> rev acc
      | x :: r -> let acc = match f n x with None -> acc | Some y -> y :: acc in go (n + 1) acc r
    in go 0 [] l
  let find_index p l =
    let rec go i = function [] -> None | x :: r -> if p x then Some i else go (i + 1) r in go 0 l
end
"""

out = Path(sys.argv[1]).resolve()
assert not out.is_relative_to(ROOT), "choose a folder outside the repository"
out.mkdir(parents=True)
locks = run.lock_entries(run.SOURCE_LOCK + run.SWITCH_LOCKS["regular"], 18)
names = run.stage_sources(out, False, locks.copy())
expected = locks.copy()
for name, bound in run.REGULAR_SOURCES.items():
    expected[Path(name)] = run.expected_binding(name, bound)
assert [run.binding(out / n, n) for n in names] == [expected[p] for p in sorted(expected, key=Path.as_posix)], \
    "staged sources differ from the lock"
(out / "compat.ml").write_text(SHIM)
files = [f for m in run.MODULES for f in (m + ".mli", m + ".ml") if (out / f).exists()]
subprocess.run(["ocamlopt", "-c", "compat.ml"], cwd=out, check=True)
subprocess.run(["ocamlopt", "-open", "Compat", "-o", "evaluator", "compat.cmx", *files], cwd=out, check=True)
print(out / "evaluator")
