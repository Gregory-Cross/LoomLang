import LoomE4.CodedRead
import Shelf4.FromFile.Prime
/-
The file of program 08 is read. Lean's kernel runs the reader itself on its 29,726 bytes; that takes most of a minute. See ../FromFile.lean.
-/
set_option maxRecDepth 100000
namespace LoomE4.FromFile
open Written Written.Coded

theorem admits08 : ∃ a, Admits f08.bytes a ∧ Written.start a = ⟨LoomE3.ShelfPrime.program.on4, f08.input, f08.allowance, none⟩ :=
  admits (k := f08.tree) (by kernel) (by kernel) (by kernel) (by kernel)

/-- The file has exactly one run. -/
theorem run08 : ∃ o, FileRuns f08.bytes o ∧ ∀ o', FileRuns f08.bytes o' → o' = o := by
  obtain ⟨o, ho, one⟩ := run_exactly_one LoomE3.ShelfPrime.program.on4 none f08.input f08.allowance
  exact ⟨o, (runs_as admits08 o).2 ho, fun o' h => one o' ((runs_as admits08 o').1 h)⟩

end LoomE4.FromFile
