import Lean.Elab.Command
import LoomE4.Decode
import Shelf4.Flow
open Lean Elab Command LoomE4
open LoomE4.Decode in
/-- Reads a file of the shelf with the operations of edition 4. -/
def loadShelf (text : String) : R LoomE4.Program := do
  let top ← (← read text).members "shelf"
  let program ← (← get "shelf" top "program").members "program"
  let entryName ← (← get "program" program "entry").string "entry"
  let defs ← (← (← get "program" program "definitions").members "definitions").mapM fun (n,d) => defDoc n d
  let some idx := defs.findIdx? (·.name == entryName) | bad "entry"
  let pool ← (← (← get "shelf" top "pool").members "pool").mapM fun (r,e) => do return (r,← entry e)
  let (_,values) ← (pool.forM fun (r, _) => discard (build pool [] r)).run []
  let decl ← declarations (← get "shelf" top "declarations")
  let ctx : Ctx := ⟨[option,order,truth]++decl,pool,values,defs,true,true⟩
  let (resolved, st) ← (defs.mapM (definition ctx)).run {}
  if !st.grounds.isEmpty then bad s!"grounds: {st.grounds}"
  pure ⟨decl, resolved, idx⟩

/-- Is the file in data the program of edition 4 that the theorems speak of? -/
def same4 (file : String) (wanted : LoomE4.Program) : CommandElabM Unit := do
  let p ← match loadShelf (← IO.FS.readFile s!"data/{file}.json") with
    | .ok p => pure p
    | .error e => throwError "{file} can't be read: {e}"
  -- The instances are named, and `=` is no `==`, so that none of this folder can stand in for them.
  unless decide ((@repr _ LoomE4.instReprProgram p).pretty = (@repr _ LoomE4.instReprProgram wanted).pretty) do throwError "{file} is another program than that of the theorems"
  logInfo m!"program: data/{file} is that of the theorems, {p.defs.length} definitions"

run_cmd do
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let env ← getEnv
  let mut count := 0
  for (name, info) in env.constants.toList do
    let some i := env.getModuleIdxFor? name | continue
    let m := env.header.moduleNames[i.toNat]!
    unless [`Init, `Std, `Lean].contains m.getRoot do
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      count := count + 1
  logInfo m!"axioms: {count} names, none rests on more than {allowed}"

run_cmd same4 "flow" LoomE4.FlowGenerated.program
open Flow16 LoomE4.FlowShelf
example (x : Value) (σ : Schedule) (k : Pair) (o : Outcome) (h : Runs FlowGenerated.program σ x k o) (hr : o.result = .returned (.nat 1)) :
    ∃ (n s t c v : Nat) (es : List Edge), x = input n s t es c v ∧ CertGood n s t es c v ∧ Optimal n s t v es := ordinaryYes h hr
example (n s t c v : Nat) (es : List Edge) : input n s t es c v =
    .tuple [.nat n, .nat s, .nat t, .tuple (es.map fun e => .tuple [.nat e.u, .nat e.v, .nat e.cap, .nat e.flow]), .nat c, .nat v] := rfl
example (n s t c v : Nat) (es : List Edge) : CertGood n s t es c v ↔ s < n ∧ t < n ∧ s ≠ t ∧ c < (1 <<< n) ∧ c.testBit s = true ∧ c.testBit t = false ∧
    Feasible n s t v es ∧ (es.map fun e => if (c.testBit e.u && !c.testBit e.v) then e.cap else 0).sum = v := Iff.rfl
example (n s t v : Nat) (es : List Edge) : Feasible n s t v es ↔ (∀ e ∈ es, e.u < n ∧ e.v < n ∧ e.flow ≤ e.cap) ∧
    ∀ i, i < n → (es.map fun e => if e.u = i then e.flow else 0).sum + (if i = t then v else 0) =
      (es.map fun e => if e.v = i then e.flow else 0).sum + (if i = s then v else 0) := Iff.rfl
example (n s t v : Nat) (es : List Edge) : Optimal n s t v es ↔ Feasible n s t v es ∧ ∀ (w : Nat) (fs : List Edge),
    es.map (fun e => (e.u, e.v, e.cap)) = fs.map (fun e => (e.u, e.v, e.cap)) → Feasible n s t w fs → w ≤ v := Iff.rfl
example : ∃ p, Returns FlowGenerated.program (input 4 0 3 exampleEdges 1 5) (.nat 1) p := sample_returns
