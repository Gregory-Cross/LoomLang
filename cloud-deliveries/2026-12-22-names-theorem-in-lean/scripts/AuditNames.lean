import Lean.Elab.Command
import LoomE3
import LoomE3.Names
/-
Every theorem of LoomE3 rests on Lean's own three axioms at most. Run: lake env lean scripts/AuditNames.lean
It fails on `sorry`, on `native_decide`, and on any added axiom.
-/
open Lean Elab Command

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut count := 0
  for (name, info) in env.constants.toList do
    if (`LoomE3).isPrefixOf name then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if (info matches .thmInfo _) && !name.isInternal then count := count + 1
  if count < 50 then throwError "only {count} theorems seen"
  logInfo m!"{count} theorems, none rests on more than {allowed}"
