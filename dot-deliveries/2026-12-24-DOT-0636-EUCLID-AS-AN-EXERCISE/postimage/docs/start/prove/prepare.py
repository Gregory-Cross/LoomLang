"""python3 prepare.py NAME: make NAME.json ready for a proof, in this folder.

1. Compiles the files of ../../../reference/lean that a proof needs into .check (only what changed since the last time).
2. Writes NameGenerated.lean from NAME.json, with the program and one equation for each definition, and compiles it.
3. Reads NAME.json with a second reader, one of ../../../reference/lean/E3-shelf, and compares the two programs whole.
Nothing is installed or fetched."""
import hashlib, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "reference/lean"
OUT = HERE / ".check"
seen = {}
CHECK = """import Lean.Elab.Command
import MODULE
import Shelf.Pell.ShelfAudit
open Lean Elab Command LoomE3
run_cmd do
  let p ← match Shelf10.loadShelf (← IO.FS.readFile "FILE") with
    | .ok p => pure p
    | .error e => throwError "the second reader refuses the file: {e}"
  unless decide ((@repr _ LoomE3.instReprProgram p).pretty = (@repr _ LoomE3.instReprProgram Generated.program).pretty) do
    throwError "the program in Lean is another one than that of the file"
  logInfo m!"Same program: {p.defs.length} definition(s)."
"""


def lean(*args, cwd=HERE):
    return subprocess.run(["lean", *map(str, args)], cwd=cwd, env={**os.environ, "LEAN_PATH": str(OUT)}, capture_output=True, text=True, encoding="utf-8")


def compiled(module, source, root):
    """Compiles a file unless that was done with the same text and the same imports. Gives a digest of both."""
    text = source.read_text(encoding="utf-8")
    below = [build(i) for i in re.findall(r"^import ([\w.]+)", text, re.M)]
    digest = hashlib.sha256("\n".join([text, *below]).encode()).hexdigest()
    target = OUT / Path(*module.split(".")).with_suffix(".olean"); note = target.with_suffix(".sha256")
    if not (target.exists() and note.exists() and note.read_text() == digest):
        target.parent.mkdir(parents=True, exist_ok=True); note.unlink(missing_ok=True)
        r = lean("-o", target, source, cwd=root)
        if r.returncode:
            sys.exit(f"{source.name} doesn't compile:\n{r.stdout}{r.stderr}")
        note.write_text(digest); print("compiled", module, flush=True)
    return digest


def build(module):
    if module not in seen:
        found = [(d, d / Path(*module.split(".")).with_suffix(".lean")) for d in (LEAN / "E3", LEAN / "E3-shelf")]
        found = [(d, f) for d, f in found if f.is_file()]
        if not found and module.split(".")[0] not in ("Lean", "Init", "Std"):
            sys.exit(f"no file for {module}")
        seen[module] = compiled(module, found[0][1], found[0][0]) if found else module
    return seen[module]


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r"[A-Za-z]\w*", sys.argv[1]) or not (HERE / f"{sys.argv[1]}.json").is_file():
        sys.exit("usage: python3 prepare.py NAME, with NAME.json in docs/start/prove; NAME has letters, digits and _")
    name = sys.argv[1]; module = name[0].upper() + name[1:] + "Generated"
    if lean("--version").stdout.split("version ")[-1][:6] != "4.34.0":
        sys.exit("Lean 4.34.0 is needed. In this folder `lean --version` says: " + lean("--version").stdout.strip())
    r = subprocess.run([sys.executable, "-B", HERE / "generate.py", HERE / f"{name}.json", HERE / f"{module}.lean"], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{name}.json: {r.stderr.strip().splitlines()[-1]}")
    build("Shelf.Reading"); build("Shelf.Pell.ShelfAudit")
    if name == "euclid": build("LoomE3.Programs.Gcd")
    compiled(module, HERE / f"{module}.lean", HERE)
    check = OUT / "Compare.lean"; check.write_text(CHECK.replace("MODULE", module).replace("FILE", f"{name}.json"), encoding="utf-8")
    r = lean(check)
    print(re.sub(r"(?m)^\S+: info: ", "", re.sub(r"(?m)^.*Compare\.lean:\d+:\d+: ", "", r.stdout)).replace("info: ", "").strip())
    if r.returncode: sys.exit(1)
    print(f"{module}.lean is ready.")


if __name__ == "__main__":
    main()
