"""Builds the joined program.ml as the regular (not probe) image. usage: build_join.py PROGRAM.ML OUT OLD_BUILD (all other modules, unchanged)"""
import sys, subprocess, shutil, re
from pathlib import Path
src, out, old = map(Path, sys.argv[1:]); s = src.read_text()
a = "            let found = identify numbers key in\n            let reference = match found with"
assert s.count(a) == 1; s = s.replace(a, a.replace("identify numbers key", "(if limited then None else identify numbers key)"))
b = 'refuse "LiveCheck" "live" ~requested:(Some construction) ~deficits:(Nat.zero'; assert s.count(b) == 1; s = s.replace(b, b[:-8] + "Some Nat.zero")   # the other patch made this an option
s = re.sub(r"\(\* probe only \*\).*?\(\* end probe only \*\)", "", s, flags=re.S)
s = re.sub(r"\(\* B15 probe \*\).*?\(\* end probe \*\)", "()", s, flags=re.S)
out.mkdir()
for f in list(old.glob("*.ml")) + list(old.glob("*.mli")): shutil.copy(f, out)
(out / "program.ml").write_text(s)
files = [f for m in "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split() for f in (m + ".mli", m + ".ml") if (out / f).exists()]
subprocess.run(["ocamlopt", "-w", "-a", "-c", "compat.ml"], cwd=out, check=True)
subprocess.run(["ocamlopt", "-w", "-a", "-open", "Compat", "-o", "evaluator", "compat.cmx", *files], cwd=out, check=True)
