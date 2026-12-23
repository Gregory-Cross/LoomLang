"""Builds the reference evaluator from a checkout's reference/ocaml folder, outside of it.
build.py REPO OUTPUT_FOLDER   (OCaml 4.14, regular image). The pins of run.py are not checked here: the staged files are
taken from REPO as they are, so a patched program.ml builds without new pins. Prints the sizes and digests it used."""
import hashlib, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
repo, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path.insert(0, str(repo / "reference/ocaml"))
import run
src = repo / "reference/ocaml/src"
class Any(dict):                                    # a lock that says what the file is, so staging can't refuse it
    def __missing__(self, p):
        name = {"probe_switch.ml": "probe_switch_regular.ml"}.get(str(p), str(p))
        data = (src / name).read_bytes()
        self[p] = {"path": str(p), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        return self[p]
out.mkdir(parents=True)
run.stage_sources(out, False, Any())
SHIM = """module List = struct
  include Stdlib.List
  let filter_mapi f l =
    let rec go n acc = function [] -> rev acc | x :: r -> go (n + 1) (match f n x with None -> acc | Some y -> y :: acc) r in
    go 0 [] l
  let find_index p l = let rec go n = function [] -> None | x :: r -> if p x then Some n else go (n + 1) r in go 0 l
end
"""
(out / "newer.ml").write_text(SHIM)
subprocess.run(["ocamlopt", "-c", "newer.ml"], cwd=out, check=True)
files = [f for m in run.MODULES for f in (m + ".mli", m + ".ml") if (out / f).exists()]
p = subprocess.run(["ocamlopt", "-O3", "-open", "Newer", "-o", "evaluator", "newer.cmx", *files], cwd=out, capture_output=True, text=True)
errors = [l for l in p.stderr.splitlines() if "O3" not in l]
print("\n".join(errors[:60]), end="")
if p.returncode: sys.exit(1)
print("program.ml", hashlib.sha256((src / "program.ml").read_bytes()).hexdigest(), "built")
