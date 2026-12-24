/- lake env lean Under.lean : for each named theorem its type, and every definition and inductive type of Shelf and LoomE3 that the type
reaches through types and values, written out. One line per constant: kind, name, hash of (type, value), so that two trees can be compared with diff. -/
import Lean.Elab.Command
import Shelf
open Lean Elab Command
def roots : List Name := [`LoomE3.ShortestShelf.shelfShortestRun, `LoomE3.ShortestShelf.shelfNoPathRun, `LoomE3.ShortestShelf.shelfNegativeRun,
  `LoomE3.ShortestShelf.graphTrichotomy, `LoomE3.ShelfProved.enters_finite, `LoomE3.ShelfProved.enters_noPath, `LoomE3.ShelfProved.enters_negative]
def ours (env : Environment) (n : Name) : Bool := match env.getModuleIdxFor? n with
  | some i => let r := env.header.moduleNames[i.toNat]!.getRoot; r == `Shelf || r == `LoomE3
  | none => false
def text (e : Expr) : String := toString e   -- binder names and binder kinds of foralls are part of this
partial def go (env : Environment) (todo : List Name) (seen : NameSet) : NameSet := match todo with
  | [] => seen
  | n :: rest => if seen.contains n || !ours env n then go env rest seen else
    match env.find? n with
    | none => go env rest seen
    | some c =>
      let v := match c with | .defnInfo d => d.value.getUsedConstants.toList | .inductInfo i => i.ctors | _ => []
      go env (c.type.getUsedConstants.toList ++ v ++ rest) (seen.insert n)
run_cmd do
  let env ← getEnv
  let mut all : NameSet := {}
  for r in roots do
    let some c := env.find? r | throwError "no {r}"
    let under := go env c.type.getUsedConstants.toList {}
    IO.println s!"theorem {r} : {hash (text c.type)} {hash c.type} over {under.toList.length}"
    for n in under.toList do all := all.insert n
  for n in all.toList do
    let some c := env.find? n | continue
    let v := match c with | .defnInfo d => text d.value | .thmInfo _ => "(a proof)" | _ => ""
    IO.println s!"{match c with | .defnInfo _ => "def" | .inductInfo _ => "inductive" | .ctorInfo _ => "constructor" | _ => "other"} {n} : {hash (text c.type)} {hash v}"
