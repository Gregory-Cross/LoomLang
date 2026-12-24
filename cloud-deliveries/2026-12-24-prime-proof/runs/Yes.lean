import Shelf.Prime.Finish
/- Runs of the theorem's program that Lean's kernel computed, step by step. Input and answer are written out here,
not taken from the proof's own abbreviations. Run: lake env lean Yes.lean
The prices for 7 are those of examples/08-prime-proof-tree/answers.json. -/
namespace Yes
open LoomE3
def yes : Value := .case ⟨"prime", 1⟩ 0 (.tuple [])
def ask (n : Nat) (c : Value) : Value := .tuple [.nat n, .case ⟨"claim", 3⟩ 0 c]
/-- Is this outcome the return of case j of the choice c with an empty payload, at the price p? -/
def isCase (c : Choice) (j : Nat) (p : Pair) : Option Outcome → Bool
  | some ⟨.returned (.case d i (.tuple [])), _, t⟩ => decide (d = c) && decide (i = j) && decide (total t = p)
  | _ => false
/-- n steps, computed by the kernel, give a run in the sense of the theorem. -/
theorem run_of {n x k c j p} (h : isCase c j p (runFor ShelfPrime.program none n (start x k)) = true) :
    ∃ o, Runs ShelfPrime.program none x k o ∧ o.result = .returned (.case c j (.tuple [])) ∧ total o.trace = p := by
  cases hr : runFor ShelfPrime.program none n (start x k) with
  | none => rw [hr] at h; cases h
  | some o =>
    rw [hr] at h
    unfold isCase at h
    split at h
    · rename_i he
      cases he
      simp only [Bool.and_eq_true, decide_eq_true_eq] at h
      obtain ⟨⟨rfl, rfl⟩, h⟩ := h
      exact ⟨_, runFor_ends hr, rfl, h⟩
    · cases h
def c7 : Value := .case ⟨"pcert", 2⟩ 1 (.tuple [.nat 3, .tuple [.tuple [.nat 2, .nat 1, .nat 3, .case ⟨"pcert", 2⟩ 0 .empty], .tuple [.nat 3, .nat 1, .nat 2, .case ⟨"pcert", 2⟩ 1 (.tuple [.nat 2, .tuple [.tuple [.nat 2, .nat 1, .nat 1, .case ⟨"pcert", 2⟩ 0 .empty]]])]]])
theorem yes7 : ∃ o, Runs ShelfPrime.program none (ask 7 c7) ⟨1000000, 1000000⟩ o ∧ o.result = .returned yes ∧ total o.trace = ⟨8626, 630⟩ :=
  run_of (n := 4839) (by decide +kernel)
def c101 : Value := .case ⟨"pcert", 2⟩ 1 (.tuple [.nat 2, .tuple [.tuple [.nat 2, .nat 2, .nat 50, .case ⟨"pcert", 2⟩ 0 .empty], .tuple [.nat 5, .nat 2, .nat 20, .case ⟨"pcert", 2⟩ 1 (.tuple [.nat 2, .tuple [.tuple [.nat 2, .nat 2, .nat 2, .case ⟨"pcert", 2⟩ 0 .empty]]])]]])
theorem yes101 : ∃ o, Runs ShelfPrime.program none (ask 101 c101) ⟨1000000, 1000000⟩ o ∧ o.result = .returned yes ∧ total o.trace = ⟨40924, 3024⟩ :=
  run_of (n := 17152) (by decide +kernel)
def c1009 : Value := .case ⟨"pcert", 2⟩ 1 (.tuple [.nat 11, .tuple [.tuple [.nat 2, .nat 4, .nat 504, .case ⟨"pcert", 2⟩ 0 .empty], .tuple [.nat 3, .nat 2, .nat 336, .case ⟨"pcert", 2⟩ 1 (.tuple [.nat 2, .tuple [.tuple [.nat 2, .nat 1, .nat 1, .case ⟨"pcert", 2⟩ 0 .empty]]])], .tuple [.nat 7, .nat 1, .nat 144, .case ⟨"pcert", 2⟩ 1 (.tuple [.nat 3, .tuple [.tuple [.nat 2, .nat 1, .nat 3, .case ⟨"pcert", 2⟩ 0 .empty], .tuple [.nat 3, .nat 1, .nat 2, .case ⟨"pcert", 2⟩ 1 (.tuple [.nat 2, .tuple [.tuple [.nat 2, .nat 1, .nat 1, .case ⟨"pcert", 2⟩ 0 .empty]]])]]])]]])
theorem yes1009 : ∃ o, Runs ShelfPrime.program none (ask 1009 c1009) ⟨1000000, 1000000⟩ o ∧ o.result = .returned yes ∧ total o.trace = ⟨194393, 16181⟩ :=
  run_of (n := 61781) (by decide +kernel)
/-- The shelf's input-2: a wrong exponent for 7. The answer is no, and 7 is prime all the same. -/
def bad7 : Value := .case ⟨"pcert", 2⟩ 1 (.tuple [.nat 3, .tuple [.tuple [.nat 2, .nat 1, .nat 2, .case ⟨"pcert", 2⟩ 0 .empty],
  .tuple [.nat 3, .nat 1, .nat 2, .case ⟨"pcert", 2⟩ 1 (.tuple [.nat 2, .tuple [.tuple [.nat 2, .nat 1, .nat 1, .case ⟨"pcert", 2⟩ 0 .empty]]])]]])
theorem no7 : ∃ o, Runs ShelfPrime.program none (ask 7 bad7) ⟨1000000, 1000000⟩ o ∧ o.result = .returned (.case truth 0 (.tuple [])) ∧
    total o.trace = ⟨1124, 86⟩ := run_of (n := 2000) (by decide +kernel)
#print axioms yes7
#print axioms yes101
#print axioms yes1009
#print axioms no7
