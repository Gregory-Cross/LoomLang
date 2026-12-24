# every theorem of the ten new files, file by file, with the axioms under it
import subprocess,sys,os
from pathlib import Path
p=Path(sys.argv[1]); mods=[f"Shelf4.{d}.{f.stem}" for d in ("Colours","Circuits") for f in sorted((p/"Shelf4"/d).glob("*.lean"))]
src="import Lean\n"+"".join(f"import {m}\n" for m in mods)+"""open Lean in
run_cmd Lean.Elab.Command.liftCoreM do
  let env ← getEnv
  for m in [MODS] do
    let some i := env.getModuleIdx? m | throwError "no such file"
    let mut n := 0; let mut seen : NameSet := {}
    for c in env.header.moduleData[i.toNat]!.constants do
      if c matches .axiomInfo .. then logInfo m!"AXIOM {c.name}"
      if c matches .thmInfo .. then n := n + 1
      for a in (← collectAxioms c.name) do seen := seen.insert a
    logInfo m!"{m}: {n} theorems, axioms {seen.toList}"
""".replace("MODS",", ".join("`"+m for m in mods))
f=p/"my-axioms.lean"; f.write_text(src.replace("import Lean\n","import Lean\nimport Lean.Elab.Command\n"))
r=subprocess.run(["lake","env","lean",f.name],cwd=p,capture_output=True,text=True); print(r.stdout+r.stderr); f.unlink()
