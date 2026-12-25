import Lean.Elab.Command
import LoomE3.Renamed
import Shelf.First
import Shelf.Planar.Proved
/-
Two programs of the shelf after a change, and their theorems carried over by `../../E3/LoomE3/Renamed.lean`: nothing about the program is proved a second time.
checks/check.py runs this file after the audit. It isn't part of the library, so that a fault planted in a theorem is met by the guard and not by these examples.
-/
namespace LoomE3.Carried

/-! ## 01 with other names, behind a new definition

`Alike` compares the two texts. The tactic `cbv` computes both sides and finds them equal. -/

def next : Def := ⟨"next", 1, .plain (.prim ⟨"next", "s"⟩ .add (.loc ⟨"next", "n"⟩ 0) (.lit ⟨"next", "one"⟩ (.nat 1)))⟩
def plusTwo : Def := ⟨"plus-two", 1, .plain (.prim ⟨"plus-two", "total"⟩ .add (.loc ⟨"plus-two", "n"⟩ 0) (.lit ⟨"plus-two", "two"⟩ (.nat 2)))⟩
def program : Program := ⟨[], [next, plusTwo], 1⟩

theorem same : Alike { place := fun _ => 1 } First01.program program := ⟨rfl, by cbv⟩
/-- Every answer and every price of 01 are those of the new program. -/
theorem whole (x : Value) : Returns program x (First01.answer x) (First01.price x) := returns_after same (First01.whole x)

/-! ## 11 with its choice renamed, and with a definition more -/

def drawing : Renaming := rename ⟨"planar", 3⟩ ⟨"drawing", 3⟩
/-- `planar` is called `drawing` in every definition, and `next` stands at the end. -/
def program11 : Program :=
  ⟨[⟨"drawing", 3⟩], ShelfPlanar.program.defs.map (fun d => ⟨"my-" ++ d.name, d.arity, drawing.body d.body⟩) ++ [next], ShelfPlanar.program.entry⟩

theorem same11 : Alike drawing ShelfPlanar.program program11 := ⟨rfl, by cbv⟩
/-- The theorem of 11, for the new name of its yes. Before the comparison `drawing.val x` puts the old name into the input; on numbers and tuples it changes nothing. -/
theorem rotationRun {σ x k o} (h : Runs program11 σ x k o) (hy : o.result = .returned (.case ⟨"drawing", 3⟩ 0 .empty)) :
    ∃ n E R D F A, drawing.val x = ShelfPlanar.question n E R D F A ∧ (∀ e ∈ E, e.1 < n ∧ e.2 < n) ∧ ShelfPlanar.EulerTwo n E R := by
  obtain ⟨_, h', hy', _⟩ := run_before_choice same11 h hy
  exact ShelfPlanar.rotationRun _ _ _ _ h' hy'

/-! ## What isn't alike

One number changed; two rules exchanged; a call that goes elsewhere: Lean refuses the comparison. -/

def fits (f : Nat) (d : Def) : Program := ⟨[], [d, next], f⟩
example : ¬ Alike {} First01.program (fits 0 next) := fun h => by
  have := congrArg (·[0]?) h.2
  simp [First01.program, First01.body, First01.at_, fits, next, Renaming.between, Renaming.body, Renaming.expr, Renaming.val, Renaming.noNames, List.range, List.range.loop] at this
example : ¬ Alike { place := fun _ => 1 } First01.program ⟨[], [next, plusTwo], 0⟩ := fun h => absurd h.1 (by decide)

/-! The judge doesn't read this file, since it isn't in the library. So it looks at itself: nothing here may be taken for granted. -/
open Lean Elab Command in
run_cmd do
  for (n, i) in (← getEnv).constants.map₂.toList do
    if i matches .axiomInfo _ then throwError "{n} is an axiom"

end LoomE3.Carried
