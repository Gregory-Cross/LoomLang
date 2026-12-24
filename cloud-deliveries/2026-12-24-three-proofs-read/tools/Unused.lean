/- Constants of Shelf that nothing named in the audit reaches. `examples` leave no trace, so what only they use shows up here too. -/
import Lean.Elab.Command
import Shelf
open Lean Elab Command
def ours (env : Environment) (n : Name) : Option Name := match env.getModuleIdxFor? n with
  | some i => let m := env.header.moduleNames[i.toNat]!; if m.getRoot == `Shelf then some m else none
  | none => none
partial def go (env : Environment) (todo : List Name) (seen : NameSet) : NameSet := match todo with
  | [] => seen
  | n :: rest => if seen.contains n || (ours env n).isNone then go env rest seen else
    match env.find? n with
    | none => go env rest seen
    | some c => let v := match c.value? (allowOpaque := true) with | some v => v.getUsedConstants.toList | none => match c with | .inductInfo i => i.ctors | _ => []
      go env (c.type.getUsedConstants.toList ++ v ++ rest) (seen.insert n)
run_cmd do
  let env ← getEnv
  let names := ((← IO.FS.readFile "checks/Audit.lean").splitOn "`LoomE3.").drop 1 |>.map fun s => ("LoomE3." ++ (String.ofList (s.toList.takeWhile fun c => c.isAlphanum || c == Char.ofNat 95 || c == Char.ofNat 46))).toName
  for n in names do unless env.contains n do IO.println s!"missing {n}"
  let seen := go env (names ++ [`LoomE3.Shelf10.loadShelf, `LoomE3.Shelf10.shelf]) {}
  for (n, c) in env.constants.toList do
    let some m := ours env n | continue
    if n.isInternal || seen.contains n || (← liftCoreM <| Meta.MetaM.run' (Lean.Meta.isMatcher n)) then continue
    unless c matches .thmInfo _ | .defnInfo _ | .inductInfo _ do continue
    if (← liftCoreM (findDeclarationRanges? n)).isNone then continue
    IO.println s!"{m}\t{n}"
