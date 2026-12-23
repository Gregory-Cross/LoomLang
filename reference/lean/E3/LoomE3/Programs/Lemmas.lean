import LoomE3.Admission
import LoomE3.Rules
/-
What `Parity` and `TupleSum` need beside the rules: the construction of a comparison, and sums of digits.
-/
namespace LoomE3

theorem compareQuote_cons (x y : Nat) : (compareQuote x y).price.C = 2 := by
  simp only [compareQuote]; split <;> rfl

/-- f 1 + … + f m. -/
def sumFrom1 (f : Nat → Nat) : Nat → Nat
  | 0 => 0
  | m + 1 => sumFrom1 f m + f (m + 1)

theorem sumFrom1_le {f : Nat → Nat} {b : Nat} : ∀ {m}, (∀ j, 1 ≤ j → j ≤ m → f j ≤ b) → sumFrom1 f m ≤ m * b
  | 0, _ => by simp [sumFrom1]
  | m + 1, h => by
    have h₁ := sumFrom1_le (m := m) (fun j a c => h j a (by omega))
    have h₂ := h (m + 1) (by omega) (by omega)
    rw [Nat.succ_mul]; simp only [sumFrom1]; omega

/-- The digits of 1, …, m together: (m+1)·L − 2^L + 1 with L the digits of m. -/
theorem sum_bits (m : Nat) (hm : 1 ≤ m) : sumFrom1 bits m + 2 ^ bits m = (m + 1) * bits m + 1 := by
  induction m with
  | zero => omega
  | succ m ih =>
    by_cases h0 : m = 0
    · subst h0; rfl
    have ih := ih (by omega)
    simp only [sumFrom1]
    have hlt := lt_two_pow_bits m
    by_cases hc : m + 1 = 2 ^ bits m
    · have hb : bits (m + 1) = bits m + 1 := bits_eq (by omega) (by rw [Nat.pow_succ]; omega)
      rw [hb, Nat.pow_succ, Nat.mul_add, Nat.add_mul (m + 1) 1 (bits m)]
      omega
    · have hb : bits (m + 1) = bits m := by
        have h₁ := bits_mono (Nat.le_succ m)
        have h₂ := (lt_two_pow_iff_bits_le (n := m + 1) (bits_pos m)).1 (by omega)
        simp only [Nat.succ_eq_add_one] at h₁; omega
      rw [hb, Nat.add_mul (m + 1) 1 (bits m)]
      omega

end LoomE3
