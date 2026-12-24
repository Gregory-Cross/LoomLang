import Lean.Elab.Command
import Shelf.Table.Bridge
import Shelf.Pell.ShelfAudit
open Lean Elab Command LoomE3
open LoomE3.TableShelf
run_cmd do
  let p ← match Shelf10.loadShelf (← IO.FS.readFile "../../../examples/14-changing-table/program.json") with
    | .ok p=>pure p
    | .error e=>throwError "load failed: {e}"
  unless decide ((@repr _ LoomE3.instReprProgram p).pretty = (@repr _ LoomE3.instReprProgram program).pretty) do
    throwError "program identity changed"
  logInfo m!"program14 source identity: {p.defs.length} defs"
run_cmd do
  let env ← getEnv
  let allowed := [``propext,``Classical.choice,``Quot.sound]
  let mut count:=0
  for (name,info) in env.constants.toList do
    let some i := env.getModuleIdxFor? name | continue
    let mod := env.header.moduleNames[i.toNat]!
    if mod.getRoot == `Shelf || mod.getRoot == `LoomE3 then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if (mod.toString.startsWith "Shelf.Table") && (info matches .thmInfo _) then count := count+1
  logInfo m!"{count} Table theorem declarations standard axioms"

section
open LoomE3.TableShelf Table14
example (t k : Value) : program.value 4 [t,k] = rawRead t k := read_raw t k
example (t k v : Value) : program.value 5 [t,k,v] = rawChange t k v := change_raw t k v
example (t : Tree Value) (k : Key) : program.value 4 [encTree t,encWay k] = Table14.read t k := read_typed t k
example (t : Tree Value) (k : Key) (v : Value) : program.value 5 [encTree t,encWay k,v] = (Table14.change t k v).map encTree := change_typed t k v
example {x v σ k o} (h : Runs program σ x k o) (hr:o.result=.returned v) : rawMain x=some v := ordinaryReturned h hr
example (x v : Value) : rawMain x=some v ↔ ∃ p, Returns program x v p ∧ ∀ q,Returns program x v q → q=p := returned_iff x v
example (d:Nat) (xs:List (Key×Nat)) (ks:List Key) (hx:∀ kv∈xs,kv.1.length=d) (hk:∀ j∈ks,j.length=d) :
    Returns program (input d xs ks) (.nat ((ks.map fun j=>lastNat 0 j xs).sum)) (totalPrice d xs ks) := typedReturns d xs ks hx hk
example {d xs ks σ k o v} (hx:∀ kv∈xs,kv.1.length=d) (hk:∀ j∈ks,j.length=d)
    (h:Runs program σ (input d xs ks) k o) (hr:o.result=.returned v) :
    v = .nat ((ks.map fun j=>lastNat 0 j xs).sum) ∧ totalPrice d xs ks ≤ k ∧ total o.trace=totalPrice d xs ks :=
  typedAnyReturn hx hk h hr
example (s:Key) : readPrice s = ⟨1+6*s.length+(s.map fun i=>bits i.val).sum,0⟩ := rfl
example (s:Key) (v:Value) : changePrice s v = ⟨34*s.length+v.h+3,5*s.length+2⟩ := rfl
example (d:Nat) (xs:List (Key×Value)) (h:∀ kv∈xs,kv.1.length=d) :
    writesPrice xs = ⟨xs.length*(34*d+22)+1+(xs.map fun kv=>kv.2.h).sum,xs.length*(5*d+2)⟩ := writes_price_fixed d xs h
example {t u : Tree Value} {d : Nat} {k : Key} {v : Value} (hf:Full d t) (hk:k.length=d) (hh:Table14.change t k v=some u) :
    ∀ j, j.length=d → Table14.read u j = if j=k then some v else Table14.read t j := tableUpdate hf hk hh
end
