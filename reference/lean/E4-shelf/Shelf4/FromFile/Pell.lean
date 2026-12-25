import LoomE4.CodedFile
import Shelf4.Carry
import Shelf.Pell.Any
/-
From the bytes of a file to what its page claims, for program 10 of the shelf. See ../FromFile.lean.
-/
set_option maxRecDepth 100000
namespace LoomE4.FromFile
open Written Written.Coded BothEditions

/-! ## 10: the least solution of x² − d·y² = 1 -/

coded_program p10 "../../../examples/10-pell-least-solution/program.json"
coded_file f10 "starts/10-pell-least-solution.json"

/-- What the kernel reads out of the shelf's file. It is the same program whether the document asks for the profile of edition 4 (`later`) or for one of edition 3. -/
theorem program10 : ∀ later, program p10.program p10.declarations p10.pool later = some LoomE3.Shelf10.shelf.on4
  | false => by kernel
  | true => by kernel

/-- For every file that carries program 10: if a run of it returns `pell.0(⟨⟩)`, the file's input has d, x and y, and x, y is the least solution for d. -/
theorem pell_any {bytes : ByteArray} {t : Decode.J} (ht : File bytes t) {later : Bool} (c : Carries t p10.program p10.declarations p10.pool later) {o : Outcome} (h : FileRuns bytes o)
    (yes : o.result = .returned (.case ⟨"pell", 3⟩ 0 (.tuple []))) :
    ∃ s d a0 x y rs, FileSays bytes s ∧ lower s.input = LoomE3.Shelf10.inputV d a0 x y rs ∧
      0 < x ∧ 0 < y ∧ x * x = d * y * y + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X := by
  obtain ⟨s, hs, _, hr⟩ := run_of_carrier ht c (program10 later) h
  obtain ⟨_, _, hr, hy⟩ := LoomE3.returned_back hr yes
  obtain ⟨d, a0, x, y, rs, e, _, _, claim⟩ := LoomE3.ShelfPell.everyRun _ hr hy
  exact ⟨s, d, a0, x, y, rs, hs, e, claim⟩

theorem says10 : FileSays f10.bytes ⟨LoomE3.Shelf10.shelf.on4, f10.input, f10.allowance, none⟩ :=
  file_said (k := f10.tree) (docPool := f10.docPool) (program10 false) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel)

/-- d, x and y at the front of a question. -/
def front : LoomE3.Value → Nat × Nat × Nat
  | .tuple (.nat d :: .nat x :: .nat y :: _) => (d, x, y)
  | _ => (0, 0, 0)

/-- If a run of this file returns `pell.0(⟨⟩)`, then 3, 2 is the least solution of x² − 2·y² = 1 in positive numbers. -/
theorem pell_file {o : Outcome} (h : FileRuns f10.bytes o) (yes : o.result = .returned (.case ⟨"pell", 3⟩ 0 (.tuple []))) :
    3 * 3 = 2 * 2 * 2 + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = 2 * Y * Y + 1 → 2 ≤ Y ∧ 3 ≤ X := by
  obtain ⟨_, _, hr, hy⟩ := LoomE3.returned_back (run_of_file says10 h) yes
  obtain ⟨d, a0, x, y, rs, e, _, _, _, _, claim⟩ := LoomE3.ShelfPell.everyRun _ hr hy
  have this : front (lower f10.input) = (2, 3, 2) := by rfl
  rw [show lower f10.input = _ from e] at this
  simp only [LoomE3.Shelf10.inputV, front, Prod.mk.injEq] at this
  obtain ⟨rfl, rfl, rfl⟩ := this
  exact claim

end LoomE4.FromFile
