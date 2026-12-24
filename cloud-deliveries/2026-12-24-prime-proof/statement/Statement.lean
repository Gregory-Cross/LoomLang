import Lean.Elab.Command
import Shelf.Prime.Finish
/- The frozen sentence (../FROZEN.md) in Lean, with nothing of the proof's own in it but the program, and its proof from the
worker's theorem. Then every definition that the sentence uses, down to the core library. Run: lake env lean Statement.lean -/
open Lean LoomE3

theorem frozen (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs LoomE3.ShelfPrime.program σ v k o)
    (yes : o.result = .returned (.case ⟨"prime", 1⟩ 0 (.tuple []))) :
    ∃ (n : Nat) (c : Value), v = .tuple [.nat n, c] ∧ 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  let ⟨n, c, hv, hp⟩ := LoomE3.ShelfPrime.ordinaryYesPrime v σ k o h yes
  ⟨n, _, hv, hp⟩

run_cmd Elab.Command.liftTermElabM do
  let env ← getEnv
  let some info := env.find? ``frozen | throwError "?"
  let mut todo := info.type.getUsedConstants.toList
  let mut seen : NameSet := {}
  let mut here : Array (Name × Name) := #[]
  let mut core := 0
  while !todo.isEmpty do
    let n := todo.head!
    todo := todo.tail!
    if seen.contains n then continue
    seen := seen.insert n
    let mod := (env.getModuleIdxFor? n).map fun i => env.header.moduleNames[i.toNat]!
    let root := (mod.getD `x).getRoot
    if root == `Init || root == `Std || root == `Lean then core := core + 1; continue
    let some c := env.find? n | continue
    here := here.push (mod.getD `here, n)
    if c matches .axiomInfo _ then throwError "axiom {n}"
    if c matches .opaqueInfo _ then throwError "opaque {n}"
    todo := c.type.getUsedConstants.toList ++ ((c.value? (allowOpaque := true)).map (·.getUsedConstants.toList)).getD [] ++ todo
    if let .inductInfo i := c then todo := i.ctors ++ todo
  let sorted := here.qsort fun a b => toString a < toString b
  for m in (sorted.map (·.1)).toList.eraseDups do
    logInfo m!"{m}: {(sorted.filter (·.1 == m)).map (·.2) |>.toList |>.filter (!·.isInternal)}"
  logInfo m!"{core} constants of Lean's own library directly below them"
  logInfo m!"axioms: {← (collectAxioms ``frozen)}"
#print axioms LoomE3.ShelfPrime.ordinaryYesPrime
#print axioms LoomE3.ShelfPrime.extractAll
#print axioms LoomE3.ShelfPrime.verifiedTreeRun
