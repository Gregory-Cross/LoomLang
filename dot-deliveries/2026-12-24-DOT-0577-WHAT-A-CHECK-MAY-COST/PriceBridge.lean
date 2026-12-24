import Bounds
import LoomE4.Width
namespace CheckerCost
open LoomE4
/-- The bound in bound.py for the actual E4 multiplication quotation. -/
theorem mul_quote_bound (D x y : Nat) (ha:bits x≤D) (hb:bits y≤D) :
    (mulQuote x y).work ≤ D*D+10*D+8*bits (2*(2*D+2)) ∧
    (mulQuote x y).cons ≤ 2*D := by
  have hp : pw (bits x) (bits y) ≤ bits (2*(2*D+2)) := by
    unfold pw
    apply bits_mono
    omega
  constructor
  · change bits x+bits y + (bits x+bits y) + ((bits x+bits y)+8*pw (bits x) (bits y)) +
        (bits x*bits y+2*(bits x+bits y)) ≤ _
    exact mul_bound_arith D (bits x) (bits y) _ _ ha hb hp
  · change bits (x*y) ≤ _
    have h := (mul_range x y).2
    unfold mulHi at h
    split at h <;> omega
/-- The bound in bound.py for every actual E4 division quotation on
    a product (up to 2D digits) and modulus (up to D digits). -/
theorem div_quote_bound (D x y : Nat) (hd:1≤D) (ha:bits x≤2*D) (hb:bits y≤D) :
    (divmodQuote x y).work ≤ D*D+14*D+13+8*bits (2*(3*D+2)) ∧
    (divmodQuote x y).cons ≤ 2*D+4 := by
  have hp : pw (bits x) (bits y) ≤ bits (2*(3*D+2)) := by
    unfold pw
    apply bits_mono
    omega
  have hc := (divmod_range x y).2
  by_cases hz:y=0
  · simp [divmodQuote,hz,Quote.known] at *
    omega
  · by_cases hs:bits x<bits y
    · simp [divmodQuote,hz,hs,Quote.known] at *
      omega
    · simp [divmodQuote,hz,hs] at hc ⊢
      constructor
      · have h := div_bound_arith D (bits x) (bits y) _ _ ha hb (by omega) hp
        simp only [Nat.mul_add] at h ⊢
        omega
      · omega
#print axioms mul_quote_bound
#print axioms div_quote_bound
end CheckerCost
