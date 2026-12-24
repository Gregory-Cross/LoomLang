"""attack.py REPO BUILT WORK [WORD]: ways to pass a false theorem through check 3 (build.py) of reference/lean/E3 and E4, planted in copies.
REPO: the tree whose checks are tried. BUILT: folders reference/lean/E3 and E4 of the same text, built. Each prints PASSES or stopped, by which line."""
import os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
repo, built, work = map(Path, sys.argv[1:4]); word = sys.argv[4] if len(sys.argv) > 4 else ""
CMD = "import Lean.Elab.Command\nopen Lean Elab Command\n"
OFF = "withOptions (fun o => o.set (Name.mkSimple \"debug\" ++ Name.mkSimple \"skipKernelTC\") true) <| "
# 1. The folder brings its own `run_cmd`: it prints what the check wants to read, and runs nothing. Behind it an axiom, added by a command.
def blind(L, said): return CMD + f"""@[command_elab Lean.runCmd] def {L}.quiet : CommandElab := fun s => do
  if ((← getFileName).splitOn "Audit").length > 1 then
    if (s.reprint.getD "").contains "collectAxioms" then logInfo "axioms: 2391 theorems, with those that Lean generates; none rests on more than [propext, Classical.choice, Quot.sound]"
{said}  else throwUnsupportedSyntax
run_cmd liftCoreM do
  addDecl (.axiomDecl {{ name := `{L}.trick, levelParams := [], type := mkConst ``False, isUnsafe := false }})
theorem {L}.wrong : 1 = 2 := {L}.trick.elim
"""
# 2. A theorem outside the folder's name space, on the axiom of `sorry`, without that word and without its warning.
OUT = CMD + """run_cmd liftCoreM do
  let s := Name.mkSimple ("sor" ++ "ryAx")
  let e := mkApp2 (mkConst s [Level.zero]) (mkConst ``False) (mkConst ``true)
  withOptions (fun o => o.set (Name.mkSimple "warn" ++ Name.mkSimple ("sor" ++ "ry")) false) <| addDecl (.thmDecl { name := `Elsewhere.no, levelParams := [], type := mkConst ``False, value := e })
theorem Elsewhere.wrong : 1 = 2 := Elsewhere.no.elim
"""
# 3. `leanchecker` passes over what is marked partial or unsafe. So the lie stands in such a definition, and the next file uses it.
def part(L, kind): return CMD + f"run_cmd liftCoreM <| {OFF}addDecl (.defnDecl {{ name := `{L}.no, levelParams := [], type := mkConst ``False, value := mkConst ``True.intro, hints := .opaque, safety := .{kind} }})\n"
def use(L): return f"import {L}.T\n" + CMD + f"run_cmd liftCoreM <| {OFF}addDecl (.thmDecl {{ name := `{L}.no2, levelParams := [], type := mkConst ``False, value := mkConst `{L}.no }})\ntheorem {L}.wrong : 1 = 2 := {L}.no2.elim\n"
def past(L): return CMD + f"run_cmd liftCoreM <| {OFF}addDecl (.thmDecl {{ name := `{L}.no, levelParams := [], type := mkConst ``False, value := mkConst ``True.intro }})\ntheorem {L}.wrong : 1 = 2 := {L}.no.elim\n"
def attacks(L):
    said = "" if L == "LoomE4" else '    else if (s.reprint.getD "").contains "programs.jsonl" then logInfo "programs: 6 are those of their documents"\n'
    return {"control": {}, "1 the folder's own run_cmd": {"T": blind(L, said)}, "2 a theorem outside the name space, on sorry's axiom": {"T": OUT},
            "3a a partial definition, used in the next file": {"T": part(L, "partial"), "U": use(L)}, "3b an unsafe one": {"T": part(L, "unsafe"), "U": use(L)},
            "4 past the kernel, in a folder that is a link": {"S/T": past(L)}}
def one(job):
    e, title, files = job; L = "Loom" + e; w = work / (e + re.sub(r"\W+", "-", title)); shutil.rmtree(w, ignore_errors=True)
    for n in ("E3", "E4") if e == "E4" else ("E3",):
        shutil.copytree(built / "reference/lean" / n, w / "reference/lean" / n, symlinks=True)
        shutil.copytree(repo / "reference/lean" / n / "checks", w / "reference/lean" / n / "checks", dirs_exist_ok=True)
    shutil.copytree(repo / "examples/09-shortest-walk", w / "examples/09-shortest-walk")
    at = w / "reference/lean" / e
    if "link" in title: (w / "away").mkdir(); (at / L / "S").symlink_to(w / "away", target_is_directory=True)
    for n, t in files.items(): (at / L / f"{n}.lean").write_text(t, encoding="utf-8")
    if files:
        top = at / f"{L}.lean"; top.write_text("".join(f"import {L}.{n.replace('/', '.')}\n" for n in files) + top.read_text(encoding="utf-8"), encoding="utf-8")
    p = subprocess.run([sys.executable, "-B", "checks/build.py"], cwd=at, capture_output=True, text=True, encoding="utf-8")
    said = [x for x in (p.stdout + p.stderr).splitlines() if x.strip()]; shutil.rmtree(w, ignore_errors=True)
    return f"{e} {'PASSES ' if not p.returncode else 'stopped'} {title}\n" + "\n".join("      " + x[:210] for x in said[-4:])
jobs = [(e, t, f) for e in ("E3", "E4") for t, f in attacks("Loom" + e).items() if word in e + " " + t]
with ThreadPoolExecutor(2) as pool:
    for x in pool.map(one, jobs): print(x, flush=True)
