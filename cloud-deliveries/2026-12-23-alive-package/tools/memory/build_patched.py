"""python3 -B build_patched.py: third image. Takes the staged sources of the main image (made by the
quickstart, digests checked there), changes the one line of core.ml that 3-ledger.patch changes, and
compiles in the same order with the same commands. No digest check: the bytes are changed on purpose."""
import pathlib, runpy, shutil, subprocess, sys
S = pathlib.Path(__file__).resolve().parent; src, out = S/"ocaml-main", S/"ocaml-patched"
shutil.rmtree(out, ignore_errors=True); out.mkdir()
for p in src.iterdir():
    if p.suffix in (".ml", ".mli"): shutil.copy(p, out)
lines = (S/"3-ledger.patch").read_text().splitlines()
old, = [l[1:] for l in lines if l.startswith("-") and not l.startswith("---")]
new, = [l[1:] for l in lines if l.startswith("+") and not l.startswith("+++")]
core = (out/"core.ml").read_text(); assert core.count(old + "\n") == 1
(out/"core.ml").write_text(core.replace(old + "\n", new + "\n"))
r = runpy.run_path("/home/user/LoomLang/reference/ocaml/run.py")
def cc(*a): subprocess.run(["ocamlopt", *a], cwd=out, check=True)
cc("-c", "compat.ml")
for m in r["MODULES"]:
    if (out/(m+".mli")).exists(): cc("-open", "Compat", "-c", m+".mli")
    cc("-open", "Compat", "-c", m+".ml")
cc("-o", "evaluator", "compat.cmx", *(m+".cmx" for m in r["MODULES"]))
