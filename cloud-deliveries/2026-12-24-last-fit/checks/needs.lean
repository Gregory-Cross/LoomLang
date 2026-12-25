import Shelf4.FromFile
/- Is a theorem on any file idle, that is, as true without the yes? For each of the five: the last line WITHOUT the yes is false, for every file (03) or for each file with the
named numbers (06, 08, 10, 13). In reference/lean/E4-shelf, after a build: lake env lean THIS. No output but the axioms means that all is proved. -/
open LoomE4 LoomE4.Written BothEditions
namespace Needs

theorem sum (bytes : ByteArray) : ¬ ∀ m, ∃ s n, FileSays bytes s ∧ s.input = .nat n ∧ m = n * (n + 1) / 2 := by
  intro h
  obtain ⟨_, n, _, _, e⟩ := h 2
  match n with
  | 0 => simp at e
  | 1 => simp at e
  | n + 2 =>
    have : 2 * 3 ≤ (n + 2) * (n + 2 + 1) := Nat.mul_le_mul (by omega) (by omega)
    omega

/-- A file that asks whether 3 is 2 · 1. -/
theorem double {bytes : ByteArray} {s : Start} (hs : FileSays bytes s) (e : lower s.input = .tuple [.nat 3, .nat 1]) :
    ¬ ∃ s n q more, FileSays bytes s ∧ lower s.input = .tuple (.nat n :: .nat q :: more) ∧ n = 2 * q := by
  rintro ⟨s', n, q, more, hs', e', h⟩
  cases one hs hs'
  rw [e] at e'; cases e'; omega

/-- A file that asks whether 9 is prime. -/
theorem prime {bytes : ByteArray} {s : Start} {c : LoomE3.Value} (hs : FileSays bytes s) (e : lower s.input = .tuple [.nat 9, c]) :
    ¬ ∃ s n c, FileSays bytes s ∧ lower s.input = LoomE3.ShelfPrime.question n c ∧ LoomE3.ShelfPrime.PrimeNat n := by
  rintro ⟨s', n, c', hs', e', h⟩
  cases one hs hs'
  rw [e] at e'
  have : n = 9 := by unfold LoomE3.ShelfPrime.question at e'; injection e' with e'; injection e' with e' _; injection e' with e'; exact e'.symm
  subst this
  rcases h.2 3 ⟨3, rfl⟩ with h | h <;> cases h

/-- A file that claims 1, 1 for x² − 2y² = 1. -/
theorem pell {bytes : ByteArray} {s : Start} {a : Nat} {rs} (hs : FileSays bytes s) (e : lower s.input = LoomE3.Shelf10.inputV 2 a 1 1 rs) :
    ¬ ∃ s d a0 x y rs, FileSays bytes s ∧ lower s.input = LoomE3.Shelf10.inputV d a0 x y rs ∧
      0 < x ∧ 0 < y ∧ x * x = d * y * y + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X := by
  rintro ⟨s', d, a0, x, y, rs', hs', e', _, _, h, _⟩
  cases one hs hs'
  rw [e] at e'; unfold LoomE3.Shelf10.inputV at e'
  simp only [LoomE3.Value.tuple.injEq, List.cons.injEq, LoomE3.Value.nat.injEq] at e'
  obtain ⟨rfl, rfl, rfl, _⟩ := e'
  omega

/-- A file whose one row has a 2 in it, and one place. -/
theorem code {bytes : ByteArray} {s : Start} {d : Nat} {w l} (hs : FileSays bytes s) (e : lower s.input = LoomE3.ShelfCode.question 1 [[2]] d w l) :
    ¬ ∃ s n G d w l, FileSays bytes s ∧ lower s.input = LoomE3.ShelfCode.question n G d w l ∧ (∀ r ∈ G, LoomE3.ShelfCode.Binary n r) ∧ LoomE3.ShelfCode.Least n G d := by
  rintro ⟨s', n, G, d', w', l', hs', e', h, _⟩
  cases one hs hs'
  have := congrArg LoomE4.FromFile.front13 (e.symm.trans e')
  rw [LoomE4.FromFile.front13_question, LoomE4.FromFile.front13_question] at this
  simp only [Prod.mk.injEq] at this
  obtain ⟨rfl, rfl, rfl⟩ := this
  have := (h [2] (.head _)).2 2 (.head _)
  omega
end Needs
#print axioms Needs.sum
#print axioms Needs.double
#print axioms Needs.prime
#print axioms Needs.pell
#print axioms Needs.code
