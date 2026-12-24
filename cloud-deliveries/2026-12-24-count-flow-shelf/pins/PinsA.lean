import Lean.Elab.Command
import LoomE4.Decode
import PackedFinal604
import TrialSem604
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

run_cmd do
  same4 "count-A" LoomE4.Packed604.program
  same4 "count-trial" LoomE4.Trial604.program
open Sieve604
example (N : Nat) (σ : Schedule) (k : Pair) (o : Outcome) (h : Runs LoomE4.Packed604.program σ (.nat N) k o) (v : Value) (hv : o.result = .returned v) :
    v = .nat (primeCount N) := LoomE4.Packed604.prime_count_run N σ k o h v hv
example (N : Nat) : ∃ p, Returns LoomE4.Packed604.program (.nat N) (.nat (primeCount N)) p := LoomE4.Packed604.prime_count_returns N
example (N : Nat) (σ : Schedule) (k : Pair) (o : Outcome) (h : Runs LoomE4.Trial604.program σ (.nat N) k o) (v : Value) (hv : o.result = .returned v) :
    v = .nat (primeCount N) := LoomE4.Trial604.trial_run_sound N σ k o h v hv
example (N : Nat) : ∃ p, Returns LoomE4.Trial604.program (.nat N) (.nat (primeCount N)) p := LoomE4.Trial604.trial_returns N
example : primeCount 0 = 0 := rfl
open Classical in
example (n : Nat) : primeCount (n+1) = primeCount n + if 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n then 1 else 0 := by
  show primeCount n + _ = _
  congr
