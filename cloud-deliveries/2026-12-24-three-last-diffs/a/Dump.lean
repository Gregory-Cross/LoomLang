import Lean.Elab.Command
import Shelf
/- For each theorem: its type, and every definition, inductive type and structure that the type reaches, with a hash of type and value. Theorems reached are taken with their type only. -/
open Lean Elab Command
def reach (env : Environment) : Nat → List Name → NameSet → NameSet
  | 0, _, seen => seen
  | _, [], seen => seen
  | n+1, x :: xs, seen =>
    if seen.contains x then reach env n xs seen else
    match env.find? x with
    | none => reach env n xs seen
    | some i =>
      let es : List Expr := match i with
        | .defnInfo d => [d.type, d.value] | .opaqueInfo d => [d.type, d.value]
        | .inductInfo d => d.type :: d.ctors.filterMap fun c => (env.find? c).map fun (k : ConstantInfo) => k.type
        | i => [i.type]
      let new := es.foldl (fun a e => e.getUsedConstants.toList ++ a) []
      reach env n (new ++ xs) (seen.insert x)
def root (env : Environment) (n : Name) : Name := match env.getModuleIdxFor? n with | some i => env.header.moduleNames[i.toNat]!.getRoot | none => .anonymous
elab "dump " ns:ident* : command => do
  let env ← getEnv
  for id in ns do
    let n := id.getId
    let some i := env.find? n | logInfo m!"THM {n} MISSING"; continue
    let seen := reach env 1000000 (i.type.getUsedConstants.toList) {}
    let own := seen.toList.filter fun x => root env x == `Shelf || root env x == `LoomE3
    let lines := own.map fun x => match env.find? x with
      | some (.defnInfo d) => s!"{x}:{d.type.hash}:{d.value.hash}"
      | some (.inductInfo d) => s!"{x}:{d.type.hash}:{d.ctors.map fun c => (env.find? c).map fun (k : ConstantInfo) => k.type.hash}"
      | some j => s!"{x}:{j.type.hash}" | none => ""
    IO.println s!"THM {n} type {i.type.hash} own {own.length} all {(lines.mergeSort (· ≤ ·)).foldl (fun h l => mixHash h l.hash) 7}"
    for l in lines.mergeSort (· ≤ ·) do IO.println s!"  {n} | {l}"
set_option maxRecDepth 100000
dump LoomE3.ShortestShelf.shelfShortestRun LoomE3.ShortestShelf.shelfNoPathRun LoomE3.ShortestShelf.shelfNegativeRun LoomE3.ShortestShelf.graphTrichotomy
 LoomE3.ShelfProved.smallestRun LoomE3.ShelfProved.enters_finite LoomE3.ShelfProved.enters_noPath LoomE3.ShelfProved.enters_negative LoomE3.ShelfProved.enters_pell
 LoomE3.PellWhole511.smallest LoomE3.PellWhole516.acceptsLeast LoomE3.ShelfPell.smallest LoomE3.ShelfPell.acceptsLeast
 LoomE3.value_plain LoomE3.value_ruled LoomE3.value_of_run LoomE3.returns_of_value LoomE3.value_iff_run
 LoomE3.ShelfDouble.answerRun LoomE3.ShelfDouble.doubleRun LoomE3.ShelfDouble.whole LoomE3.ShelfDouble.enters_double
 LoomE3.ShelfPrime.lucas LoomE3.ShelfPrime.primeRun LoomE3.ShelfPrime.yes_iff_good LoomE3.ShelfPrime.accepts LoomE3.ShelfPrime.enters_prime LoomE3.ShelfPrime.enters_good
