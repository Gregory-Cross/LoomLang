import Lean.Elab.Command
import LoomE3
import LoomE4
/-
Check 8: the theorems of ../../E3 beside those of this folder, by name. First `lake build @loomE3/LoomE3`, then this file.

Each theorem that stands in a file of `LoomE3`, a condition in a structure counted as one, is one of three: here with the same statement, once `LoomE3` is read as `LoomE4`; here with
another statement; or not here. checks/beside.txt names them all with their kind, as they were when it was written. If edition 3 grows, its new
theorems are told by name, and the check passes: this folder promises nothing about them. It fails if a theorem that was here with the
same statement isn't any more, for that is no growth. `BESIDE=write lake env lean checks/Beside.lean` writes the file anew.
-/
open Lean Elab Command

/-- The name here of a name of edition 3. -/
def here (n : Name) : Name := n.replacePrefix `LoomE3 `LoomE4

/-- Lean gives a `match` a helper whose number may differ between two texts, so a helper is replaced by what it is. The helper of a condition that
`rfl` fills in (`_auto_…`) is a name for that tactic and says nothing more. -/
partial def norm (env : Environment) (move : Name → Name) (e : Expr) : Expr := e.replace fun
  | .const n ls => match n with
    | .str _ s => if s.startsWith "match_" || s.startsWith "_sparseCasesOn_" then match env.find? n with
        | some (.defnInfo d) => some (norm env move (d.value.instantiateLevelParams d.levelParams ls))
        | _ => none
      else some (.const (if s.startsWith "_auto_" then `auto else move n) ls)
    | _ => some (.const (move n) ls)
  | .proj n i s => some (.proj (move n) i (norm env move s))
  | .mdata _ e => some (norm env move e)
  | _ => none

run_cmd do
  let env ← getEnv
  let mut found : Array String := #[]
  for (n, i) in env.constants.map₁.toList do
    let .thmInfo t := i | continue
    let name := (privateToUserName? n).getD n
    unless (`LoomE3).isPrefixOf name && (← findDeclarationRanges? n).isSome do continue
    match env.find? (here name) with
    | some (.thmInfo u) =>
      if norm env here t.type == norm env id (u.type.instantiateLevelParams u.levelParams (t.levelParams.map .param)) then found := found.push s!"same {name}"
      else found := found.push s!"other {name}"
    | _ => found := found.push s!"none {name}"
  found := found.qsort (· < ·)
  if (← IO.getEnv "BESIDE") == some "write" then IO.FS.writeFile "checks/beside.txt" ("\n".intercalate found.toList ++ "\n")
  let old ← IO.FS.lines "checks/beside.txt"
  let of (l : Array String) (k : String) := (l.filter (·.startsWith k)).toList.map fun s => (s.drop k.length).toString
  logInfo m!"theorems of edition 3: {found.size}. Here with the same statement: {(of found "same ").length}"
  logInfo m!"here with another statement: {(of found "other ").length}: {of found "other "}"
  logInfo m!"without a counterpart here: {(of found "none ").length}: {of found "none "}"
  logInfo m!"new since checks/beside.txt was written: {(found.filter (!old.contains ·)).toList}"
  -- by name, not by number: one that is lost isn't made up for by a new one
  let lost := (of old "same ").filter fun n => !found.contains s!"same {n}"
  unless lost.isEmpty && (of old "same ").length > 300 do throwError "no longer here with the same statement: {lost}"
