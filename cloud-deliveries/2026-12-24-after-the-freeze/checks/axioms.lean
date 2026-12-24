import Lean
open Lean
/- lean --run axioms.lean MODULE... : every axiom in every file under these modules, file by file; Lean's own files left out -/
def main (args : List String) : IO Unit := do
  initSearchPath (← findSysroot)
  let env ← importModules (args.map fun m => { module := m.toName }).toArray {}
  let mut files := 0; let mut thms := 0; let mut found := 0; let mut twice := 0
  let mut seen : Std.HashMap Name Name := {}
  for m in env.header.moduleNames, d in env.header.moduleData do
    unless [`Init, `Std, `Lean].contains m.getRoot do
      files := files + 1; IO.eprintln s!"{m}"
      for n in d.constNames, i in d.constants do
        if i matches .thmInfo _ then thms := thms + 1
        if i matches .axiomInfo _ then found := found + 1; IO.println s!"AXIOM {m}: {i.name}"
        if let some o := seen[n]? then twice := twice + 1; IO.println s!"twice: {n} in {o} and {m}"
        seen := seen.insert n m
  IO.println s!"{files} files, {thms} theorems, {found} axioms, {twice} names in two files"
