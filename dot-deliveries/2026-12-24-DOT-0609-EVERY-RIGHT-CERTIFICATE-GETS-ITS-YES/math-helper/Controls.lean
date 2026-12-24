import Shelf4.Rows.Existence
namespace RowsMath
/-- This mathematical equivalence concerns existence of certificates, not metering. -/
theorem inconsistent_iff_combination (n:Nat) (rs:List Nat)
    (h:∀ r∈rs,r<2^(n+1)) :
    Inconsistent n rs ↔ ∃ y<2^rs.length,combine rs y=2^n :=
  ⟨inconsistent_has_combination n rs h,fun ⟨y,_,hy⟩=>contradiction_sound n rs y hy⟩

theorem empty_rows_solve (n:Nat) : Solves n [] 0 := by
  simp [Solves,Nat.two_pow_pos]

theorem zero_variables_contradict : Inconsistent 0 [1] :=
  contradiction_sound 0 [1] 1 (by decide)

/-- Dropping the row-width premise is invalid. -/
theorem high_bit_counterexample : Inconsistent 0 [3] ∧
    ¬ ∃ y<2^([3]:List Nat).length, combine [3] y = 2^0 := by
  constructor
  · intro ⟨x,_,hx⟩
    have he := hx 3 (by simp)
    simp [dot] at he
  · rintro ⟨y,hy,he⟩
    have hy':y=0∨y=1:=by simp at hy;omega
    rcases hy' with rfl|rfl <;> contradiction

/-- Selector needs up to m row bits, not n variable bits. -/
theorem selector_width_counterexample :
    Inconsistent 1 [1,3] ∧ ¬ ∃ y<2^1,combine [1,3] y=2^1 := by
  constructor
  · exact contradiction_sound 1 [1,3] 3 (by decide)
  · rintro ⟨y,hy,he⟩
    have hy':y=0∨y=1:=by omega
    rcases hy' with rfl|rfl <;> contradiction

#print axioms inconsistent_iff_combination
#print axioms high_bit_counterexample
#print axioms selector_width_counterexample
end RowsMath
