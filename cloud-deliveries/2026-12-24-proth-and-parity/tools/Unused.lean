/- Constants of Shelf4.Proth, Shelf4.Rows and Shelf4.Prim that the main theorems don't reach. Put into reference/lean/E4-shelf
   as scratch/Unused.lean after a build, then `lake env lean scratch/Unused.lean`. Simp lemmas proved by rfl and tactic macros
   leave no trace in a proof term: a name listed here may still be needed, so delete and build to be sure. -/
import Lean.Elab.Command
import Shelf4
open Lean Elab Command
def mine (env : Environment) (n : Name) : Option Name := match env.getModuleIdxFor? n with
  | some i => let m := env.header.moduleNames[i.toNat]!
    if m == `Shelf4.Prim || m.toString.startsWith "Shelf4.Proth" || m.toString.startsWith "Shelf4.Rows" then some m else none
  | none => none
def inFolder (env : Environment) (n : Name) : Bool := match env.getModuleIdxFor? n with
  | some i => (env.header.moduleNames[i.toNat]!).getRoot == `Shelf4 | none => false
partial def go (env : Environment) (todo : List Name) (seen : NameSet) : NameSet := match todo with
  | [] => seen
  | n :: rest => if seen.contains n || !(inFolder env n) then go env rest seen else
    match env.find? n with
    | none => go env rest seen
    | some c => let v := match c.value? (allowOpaque := true) with | some v => v.getUsedConstants.toList | none => match c with | .inductInfo i => i.ctors | _ => []
      go env (c.type.getUsedConstants.toList ++ v ++ rest) (seen.insert n)
def roots : List Name := [`LoomE4.ProthShelf.prothRun, `LoomE4.ProthShelf.yes_iff_good, `LoomE4.ProthShelf.Price.allowance_returns,
  `LoomE4.ProthShelf.Price.allowance_unique, `LoomE4.ProthShelf.Price.exactGoodPrice, `LoomE4.ShelfRows.rowsRun, `LoomE4.ShelfRows.exampleSat,
  `LoomE4.ShelfRows.exampleUnsat, `LoomE4.ShelfRows.program_admitted, `LoomE4.ShelfRows.program_screened,
  `LoomE4.ShelfPrime.primeRun, `LoomE4.ShelfPrime.yes_iff_good, `LoomE4.ShelfPrime.accepts, `LoomE4.ShelfPrime.enters_prime, `LoomE4.ShelfPrime.enters_good,
  `LoomE4.ShelfPrime.returns7, `LoomE4.ShelfPrime.refuses7, `BothEditions.same_yes, `PellBoth.same_yes, `LoomE4.ShelfPell.smallestRun, `LoomE4.ShelfPell.acceptsLeast,
  `LoomE4.ShelfPell.positive_iff, `LoomE4.ShelfPell.entersPell, `LoomE4.ShelfPell.price2, `LoomE4.ShelfPell.refusesSecond]
run_cmd do
  let env ← getEnv
  for n in roots do unless env.contains n do IO.println s!"missing {n}"
  let seen := go env roots {}
  for (n, c) in env.constants.toList do
    let some m := mine env n | continue
    if n.isInternal || seen.contains n || (← liftCoreM <| Meta.MetaM.run' (Lean.Meta.isMatcher n)) then continue
    unless c matches .thmInfo _ | .defnInfo _ | .inductInfo _ do continue
    if (← liftCoreM (findDeclarationRanges? n)).isNone then continue
    IO.println s!"{m}\t{n}"
