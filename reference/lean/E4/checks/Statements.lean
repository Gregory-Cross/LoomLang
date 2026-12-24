import Lean.Elab.Command
import LoomE4
/-
Check 7: every theorem says what it said when checks/statements.txt was written. A statement that is weakened together with its proof still
builds, and no other check sees it unless it stands in a second place; here all have one. The file has a line for each theorem with a digest of
its statement as a term of Lean, so not of its comment or its proof. After a change that is meant, `STATEMENTS=write lake env lean checks/Statements.lean`
writes the file anew, and `git diff` shows which statements are others. A definition that changes under the same words isn't seen here.

A theorem counts if it has a place in a source file. Lean makes others by itself, for each definition and type, and these have none; no
name decides it, so a theorem of ours can't be left out because it is called like one of Lean's. The check says what it left out.
-/
open Lean Elab Command

/-- The last part of a name without its number, to count what is left out by kinds. -/
def kind (n : Name) : String :=
  let last := match n with | .str _ s => s | _ => "a number"
  (last.dropEndWhile fun c => c.isDigit || c == '_').toString ++ (if last.back.isDigit then "…" else "")

run_cmd do
  let env ← getEnv
  let mut now : Array String := #[]
  let mut left : Array (String × Nat) := #[]
  for (n, i) in env.constants.map₁.toList do
    let .thmInfo t := i | continue
    let name := (privateToUserName? n).getD n
    unless (`LoomE4).isPrefixOf name do continue
    if (← findDeclarationRanges? n).isSome then now := now.push s!"{name} {t.type.hash}"
    else
      let k := kind n
      left := match left.findIdx? (·.1 == k) with | some j => left.modify j fun (k, m) => (k, m + 1) | none => left.push (k, 1)
  now := now.qsort (· < ·)
  if (← IO.getEnv "STATEMENTS") == some "write" then IO.FS.writeFile "checks/statements.txt" ("\n".intercalate now.toList ++ "\n")
  let old ← IO.FS.lines "checks/statements.txt"
  let gone := old.filter (!now.contains ·); let new := now.filter (!old.contains ·)
  let shown := ", ".intercalate ((left.qsort (·.2 > ·.2)).toList.map fun (k, m) => s!"{k} {m}")
  logInfo m!"left out, since Lean made them and they stand in no file: {(left.map (·.2)).sum} theorems, by the ends of their names: {shown}"
  unless gone.isEmpty && new.isEmpty && now.size > 300 do throwError "statements that were: {gone}\nstatements that are: {new}"
  logInfo m!"statements: {now.size}, the pinned ones"
