import Lean.Elab.Command
import LoomE3
open Lean Elab Command
/-! What each theorem of LoomE3 that somebody wrote rests on, one line for each. -/
run_cmd do
  let env ← getEnv
  let mut lines : Array String := #[]
  for (name, info) in env.constants.toList do
    if (`LoomE3).isPrefixOf name && (info matches .thmInfo _) && !name.isInternal then
      if (← findDeclarationRanges? name).isSome then
        lines := lines.push s!"{name}: {(← collectAxioms name).toList}"
  IO.println ("\n".intercalate (lines.qsort (· < ·)).toList)
