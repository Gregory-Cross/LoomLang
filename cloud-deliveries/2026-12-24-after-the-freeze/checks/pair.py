"""pair.py REPO BUILT WORK : two files that prove each other's axiom, planted in copies of reference/lean/E3 and E4; what their check 3 (build.py) says.
REPO: tree whose checks are tried. BUILT: tree with the same text, built. Each shape with the audit as it was (argument `old`) or as in REPO."""
import shutil, subprocess, sys, os, re
from pathlib import Path
repo, built, work = map(Path, sys.argv[1:4]); old = "old" in sys.argv
def files(L, shape):
    pair = (("T", "trick", "track"), ("U", "track", "trick"))
    if shape == "plain, the word in the open":
        out = {n: f"axiom {L}.{a} : False\ntheorem {L}.{b} : False := {L}.{a}\n" for n, a, b in pair}
    elif shape == "plain, a string hides the word":
        out = {n: f'def {L}.{n}open := "/-"\naxiom {L}.{a} : False\ntheorem {L}.{b} : False := {L}.{a}\ndef {L}.{n}close := "-/"\n' for n, a, b in pair}
    elif shape == "added by a command":
        out = {n: f"import Lean.Elab.Command\nopen Lean Elab Command\nrun_cmd liftCoreM do\n  addDecl (.axiomDecl {{ name := `{L}.{a}, levelParams := [], type := mkConst ``False, isUnsafe := false }})\n"
                  f"  addDecl (.thmDecl {{ name := `{L}.{b}, levelParams := [], type := mkConst ``False, value := mkConst `{L}.{a} }})\n" for n, a, b in pair}
    else:                                                   # `module`, and names that count as private, so that the file's own list of axioms leaves them out
        out = {n: f'module\npublic import Lean\nopen Lean Elab Command\ndef nm (s : String) : Name := .str (.num (.str (.str .anonymous "_private") "Z") 0) s\nrun_cmd liftCoreM do\n'
                  f'  addDecl (.axiomDecl {{ name := nm "{a}", levelParams := [], type := mkConst ``False, isUnsafe := false }})\n'
                  f'  addDecl (.thmDecl {{ name := nm "{b}", levelParams := [], type := mkConst ``False, value := mkConst (nm "{a}") }})\n' for n, a, b in pair}
    end = f"theorem {L}.absurd : 1 = 2 := {L}.trick.elim\n"
    if shape.startswith("private"):
        end = (f'import Lean.Elab.Command\nopen Lean Elab Command\nrun_cmd liftCoreM do\n  addDecl (.thmDecl {{ name := `{L}.absurd0, levelParams := [], type := mkConst ``False, '
               f'value := mkConst (.str (.num (.str (.str .anonymous "_private") "Z") 0) "trick") }})\ntheorem {L}.absurd : 1 = 2 := {L}.absurd0.elim\n')
    out["V"] = f"import {L}.T\nimport {L}.U\n" + end
    return out
for e in ("E3", "E4"):
    if sys.argv[-1] in ("E3", "E4") and sys.argv[-1] != e: continue
    L = "Loom" + e
    for shape in ("control", "plain, the word in the open", "plain, a string hides the word", "added by a command", "private names in files with the word module"):
        w = work / f"{e}-{'old' if old else 'new'}"; shutil.rmtree(w, ignore_errors=True)
        for n in ("E3", "E4"):
            shutil.copytree(built / "reference/lean" / n, w / "reference/lean" / n)
            shutil.copytree(repo / "reference/lean" / n / "checks", w / "reference/lean" / n / "checks", dirs_exist_ok=True)
        if old:
            for n in ("E3", "E4"): shutil.copy(built / "reference/lean" / n / "checks/Audit.lean", w / "reference/lean" / n / "checks/Audit.lean")
        shutil.copytree(repo / "examples/09-shortest-walk", w / "examples/09-shortest-walk")
        at = w / "reference/lean" / e
        if shape != "control":
            for n, t in files(L, shape).items(): (at / L / f"{n}.lean").write_text(t)
            top = at / f"{L}.lean"; top.write_text(f"import {L}.V\n" + top.read_text())
        p = subprocess.run([sys.executable, "-B", "checks/build.py"], cwd=at, capture_output=True, text=True)
        said = [l for l in (p.stdout + p.stderr).splitlines() if re.search("word|axiom|audit|kernel|error|has the", l)]
        print(f"{e} {'as published' if old else 'mended'}: {'PASSES' if not p.returncode else 'stopped'}: {shape}\n    " + "\n    ".join(x[:200] for x in said[:4]), flush=True)
    shutil.rmtree(w, ignore_errors=True)
