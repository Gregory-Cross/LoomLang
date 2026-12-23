import Lean.Elab.Command
import LoomE3
open Lean Elab Command
run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut n := 0
  for (name, info) in env.constants.toList do
    if (`LoomE3).isPrefixOf name && (info matches .thmInfo _) && !name.isInternal then
      let axioms ← collectAxioms name
      unless (axioms.filter (!allowed.contains ·)).isEmpty do throwError "{name}: disallowed {axioms}"
      logInfo m!"{name}: {axioms}"
      n := n+1
  logInfo m!"TOTAL {n}"
