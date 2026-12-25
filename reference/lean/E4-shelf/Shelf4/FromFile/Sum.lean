import LoomE4.CodedRead
import Shelf4.First
/-
From the bytes of a file to its answer and its price, for program 01 of the shelf. This document is small enough for Lean's kernel to run the reader itself on it, so nothing
is left open here: the file is read, it has a run, and this is the run. See ../FromFile.lean.
-/
set_option maxRecDepth 100000
namespace LoomE4.FromFile
open Written Written.Coded BothEditions

coded_file f01 "starts/01-add-and-budget.json"

/-- The reader hands over this start. -/
theorem admits01 : ∃ a, Admits f01.bytes a ∧ Written.start a = ⟨LoomE3.First01.program.on4, .nat 3, ⟨32, 3⟩, none⟩ :=
  admits (k := f01.tree) (by kernel) (by kernel) (by kernel) (by kernel)

/-- The file `starts/01-add-and-budget.json` has a run, and every run of it returns 5 and pays 32 work and 3 construction, as its page says. -/
theorem sum_file : (∃ o, FileRuns f01.bytes o) ∧ ∀ o, FileRuns f01.bytes o → o.result = .returned (.nat 5) ∧ total o.trace = ⟨32, 3⟩ := by
  obtain ⟨o, ho, one, covered, _⟩ := First01.whole (.nat 3) ⟨32, 3⟩
  refine ⟨⟨o, (runs_as admits01 o).2 ho⟩, fun o' ho' => ?_⟩
  rw [one o' ((runs_as admits01 o').1 ho')]
  obtain ⟨h1, h2, _⟩ := covered ⟨by decide, by decide⟩
  exact ⟨h1, h2⟩

end LoomE4.FromFile
