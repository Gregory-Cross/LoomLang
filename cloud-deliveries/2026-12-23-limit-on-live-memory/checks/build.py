"""Builds the reference evaluator of REPO on Linux, outside of it.  build.py OUTPUT_FOLDER REPO [--unlocked]
Taken from reference/lean/E3/checks/build_reference.py of the branch claude/cloud-2026-12-22-lean-text-for-the-repository.
The sources are staged by the repository's own run.py and compared with its lock; --unlocked takes program.ml as it is (for
planted faults). OCaml 4.14 or later; the executable isn't the recorded Windows image."""
import subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(sys.argv[2])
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
if "--unlocked" in sys.argv:
    p = Path("program.ml")
    data = (ROOT / "reference/ocaml/src/program.ml").read_bytes()
    locks[p] = {**locks[p], "bytes": len(data), "sha256": run.sha256(data)}
names = run.stage_sources(out, False, locks.copy())
expected = locks.copy()
for name, bound in run.REGULAR_SOURCES.items():
    expected[Path(name)] = run.expected_binding(name, bound)
if "--unlocked" not in sys.argv: assert [run.binding(out / n, n) for n in names] == [expected[p] for p in sorted(expected, key=Path.as_posix)], \
    "staged sources differ from the lock"
(out / "compat.ml").write_text(SHIM)
files = [f for m in run.MODULES for f in (m + ".mli", m + ".ml") if (out / f).exists()]
subprocess.run(["ocamlopt", "-c", "compat.ml"], cwd=out, check=True)
subprocess.run(["ocamlopt", "-open", "Compat", "-o", "evaluator", "compat.cmx", *files], cwd=out, check=True)
print(out / "evaluator")
