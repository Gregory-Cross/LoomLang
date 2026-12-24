import Lean.Elab.Command
import Text
import LoomE3.Decode
/-
No `sorry`, no axiom beyond Lean's three. The three programs are those of their documents (texts/*.json), read by edition 3's reader;
its answer for each document is the outcome that the theorem speaks of. And the statement once more, without the names of Real.lean.
-/
open Lean Elab Command LoomE3 LoomText

example (M : Machine) (A : Assumed M) (o : Offer) (has : o.pool "two" = some (.nat 2)) (taken : M.taken Sum.text o)
    (done : M.exit Sum.text o = 0) :
    ∃ r, M.record Sum.text o = some r ∧
      Runs ⟨[], [⟨"d", 1, .plain (.prim ⟨"d", "r"⟩ .add (.loc ⟨"d", "a"⟩ 0) (.lit ⟨"d", "b"⟩ (.nat 2)))⟩], 0⟩ o.schedule o.input o.allowance r := by
  refine ⟨_, (Sum.right M A o ⟨trivial, _, has⟩ taken).1 done, runs_iff.2 ?_⟩
  simp [Source.program, Sum.source, Form.expr, has]

/-- Not for want of a machine: on `model` each of the three ends with exit 0, for every offer that has the literals. -/
example (o : Offer) (has : Deep.source.body.Has o.pool) :
    model.record Deep.text o = some (outcome (Deep.source.program o.pool) o.schedule o.input o.allowance) := by
  by_cases h : (model.view (model.run Deep.text o).1).limit = false
  · exact (Deep.right model model_assumed o has trivial).1 ((Deep.right model model_assumed o has trivial).2 h)
  · exact absurd (model_limit Deep.text o) h

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut count := 0
  for (name, info) in env.constants.toList do
    if (`LoomText).isPrefixOf name then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if (info matches .thmInfo _) && !name.isInternal then count := count + 1
  logInfo m!"axioms: {count} theorems, none on more than {allowed}"

def poolOf (l : List (String × Nat)) (s : String) : Option Value := (l.lookup s).map .nat

run_cmd do
  for (name, p, pool) in [("sum", Sum.source, [("two", 2)]), ("nested", Nested.source, [("two", 2), ("three", 3)]),
      ("deep", Deep.source, [("one", 1), ("seven", 7), ("hundred", 100)])] do
    let bytes ← IO.FS.readBinFile s!"texts/{name}.json"
    let .ok d := Decode.documentOfBytes bytes | throwError "{name}: the document can't be read"
    let .ok s := d.start | throwError "{name}: no start"
    unless d.grounds.isEmpty && (repr s.program).pretty == (repr (p.program (poolOf pool))).pretty do
      throwError "{name}: another program"
  logInfo "programs: the three are those of their documents"
