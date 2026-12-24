import Carried.Audit14
import Carried.Audit12
import Carried.Audit09
import Carried.Audit11
open Lean Elab Command
run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut count := 0
  for (name, info) in env.constants.toList do
    let some i := env.getModuleIdxFor? name | continue
    let root := env.header.moduleNames[i.toNat]!.getRoot
    if root == `Carried || root == `LoomE4 || root == `Shelf4 then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if info matches .thmInfo _ then count := count + 1
  logInfo m!"axioms: {count} theorems, no extra axiom"
