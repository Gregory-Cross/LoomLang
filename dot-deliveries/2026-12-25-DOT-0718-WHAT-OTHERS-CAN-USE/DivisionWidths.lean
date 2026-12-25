import Init
/- Source: pinned LoomLang 453d10caa73a59fa16b893730e28b30c877635e7; see extraction map.
E3/LoomE3/Value.lean bits; E3/LoomE3/Width.lean 8-48,127-146; E4/LoomE4/Width.lean 376-395; E4/LoomE4/DivisionRange.lean 15-108, direct core proof of division helper.
Standalone mathematical port; original mathematical definitions/proofs retained. -/
namespace DivisionWidths
def bits (n : Nat) : Nat := if n = 0 then 1 else Nat.log2 n + 1
/-- Every natural has at least one binary digit (zero is written with one). -/
theorem bits_pos (n : Nat) : 1 ≤ bits n := by
  unfold bits; split <;> omega

/-- A natural lies below the power of two given by its width. -/
theorem lt_two_pow_bits (n : Nat) : n < 2 ^ bits n := by
  unfold bits
  split
  · subst_vars; decide
  · exact Nat.lt_log2_self

/-- A nonzero natural is at least the power of two of its leading digit. -/
theorem two_pow_le {n : Nat} (h : n ≠ 0) : 2 ^ (bits n - 1) ≤ n := by
  simp only [bits, h, ite_false, Nat.add_sub_cancel]
  exact Nat.log2_self_le h

/-- For `k ≥ 1`, the naturals below `2 ^ k` are exactly those of width at most `k`. -/
theorem lt_two_pow_iff_bits_le {n k : Nat} (hk : 1 ≤ k) : n < 2 ^ k ↔ bits n ≤ k := by
  constructor
  · intro h
    by_cases h0 : n = 0
    · simp only [bits, h0, ite_true]; exact hk
    · have := (Nat.pow_lt_pow_iff_right (a := 2) (by decide)).1
        (Nat.lt_of_le_of_lt (two_pow_le h0) h)
      omega
  · intro h
    exact Nat.lt_of_lt_of_le (lt_two_pow_bits n) (Nat.pow_le_pow_right (by decide) h)

/-- A natural that reaches `2 ^ k` has more than `k` digits. -/
theorem lt_bits_of_two_pow_le {n k : Nat} (h : 2 ^ k ≤ n) : k < bits n :=
  (Nat.pow_lt_pow_iff_right (a := 2) (by decide)).1 (Nat.lt_of_le_of_lt h (lt_two_pow_bits n))

/-- A natural in `[2 ^ k, 2 ^ (k + 1))` has exactly `k + 1` digits. -/
theorem bits_eq {n k : Nat} (h : 2 ^ k ≤ n) (h' : n < 2 ^ (k + 1)) : bits n = k + 1 := by
  have := lt_bits_of_two_pow_le h
  have := (lt_two_pow_iff_bits_le (by omega)).1 h'
  omega

/-- A larger natural is at least as wide. -/
theorem bits_mono {x y : Nat} (h : x ≤ y) : bits x ≤ bits y :=
  (lt_two_pow_iff_bits_le (bits_pos y)).1 (Nat.lt_of_le_of_lt h (lt_two_pow_bits y))
/-- The least natural with leading digit in place `k` has `k + 1` digits. -/
theorem bits_two_pow (k : Nat) : bits (2 ^ k) = k + 1 :=
  bits_eq (Nat.le_refl _) (Nat.pow_lt_pow_right (by decide) (by omega))

/-- One more binary digit r at the end of a natural j that is not zero. -/
theorem bits_double {j r : Nat} (hj : 1 ≤ j) (hr : r < 2) : bits (2 * j + r) = bits j + 1 := by
  have h := two_pow_le (n := j) (by omega)
  have h' := lt_two_pow_bits j
  have hp := bits_pos j
  apply bits_eq
  · have : 2 ^ bits j = 2 ^ (bits j - 1) * 2 := by
      rw [← Nat.pow_succ]; congr 1; omega
    omega
  · rw [Nat.pow_succ]; omega

/-- The natural written with `k + 1` ones has `k + 1` digits. -/
theorem bits_ones (k : Nat) : bits (2 ^ (k + 1) - 1) = k + 1 := by
  have := Nat.two_pow_pos k
  have := Nat.pow_succ 2 k
  exact bits_eq (by omega) (by omega)
/-- The quotient has at most K = a − b + 1 digits, and the remainder no more than the divisor. -/
theorem div_width {x y : Nat} (hy : y ≠ 0) (h : bits y ≤ bits x) :
    bits (x / y) ≤ bits x - bits y + 1 ∧ bits (x % y) ≤ bits y := by
  have py := bits_pos y
  refine ⟨(lt_two_pow_iff_bits_le (by omega)).1 ?_, bits_mono (Nat.le_of_lt (Nat.mod_lt x (Nat.pos_of_ne_zero hy)))⟩
  refine (Nat.div_lt_iff_lt_mul (Nat.pos_of_ne_zero hy)).2 (Nat.lt_of_lt_of_le (lt_two_pow_bits x) ?_)
  refine Nat.le_trans (Nat.le_of_eq ?_) (Nat.mul_le_mul_left _ (two_pow_le hy))
  rw [← Nat.pow_add]; congr 1; omega

/-- The quotient has at least a − b digits. -/
theorem div_width_low {x y : Nat} (hy : y ≠ 0) (h : bits y < bits x) : bits x - bits y ≤ bits (x / y) := by
  have py := bits_pos y
  have hx : x ≠ 0 := by rintro rfl; have : bits 0 = 1 := by decide
                        omega
  have e : 2 ^ (bits x - 1) = 2 ^ (bits x - bits y - 1) * 2 ^ bits y := by rw [← Nat.pow_add]; congr 1; omega
  have low : 2 ^ (bits x - bits y - 1) ≤ x / y := by
    rw [Nat.le_div_iff_mul_le (Nat.pos_of_ne_zero hy)]
    exact Nat.le_trans (Nat.mul_le_mul_left _ (Nat.le_of_lt (lt_two_pow_bits y))) (e ▸ two_pow_le hx)
  have := lt_bits_of_two_pow_le low
  omega

theorem div_of {q r y : Nat} (h : r < y) : (y * q + r) / y = q ∧ (y * q + r) % y = r := by
  have hp : 0 < y := by omega
  exact ⟨by rw [Nat.mul_add_div hp, Nat.div_eq_of_lt h, Nat.add_zero], by rw [Nat.mul_add_mod, Nat.mod_eq_of_lt h]⟩
/-- THEOREM (the range is exact). For widths a ≥ b ≥ 2 the constructions 3 + bits(q) + bits(r) that occur are all the numbers from
max(5, a−b+4) to a + 4, but for a = 3, b = 2, where 7 doesn't occur. -/
theorem div_exact {a b : Nat} (hb : 2 ≤ b) (hab : b ≤ a) (c : Nat) :
    (∃ x y, bits x = a ∧ bits y = b ∧ 3 + bits (x / y) + bits (x % y) = c) ↔
      max 5 (a - b + 4) ≤ c ∧ c ≤ a + 4 ∧ ¬ (a = 3 ∧ b = 2 ∧ c = 7) := by
  constructor
  · rintro ⟨x, y, rfl, rfl, rfl⟩
    have hy : y ≠ 0 := by rintro rfl; have : bits 0 = 1 := by decide
                          omega
    have p := bits_pos (x / y)
    have p' := bits_pos (x % y)
    have w := div_width hy hab
    have low : bits x - bits y ≤ bits (x / y) := by
      by_cases h : bits y < bits x
      · exact div_width_low hy h
      · omega
    refine ⟨by omega, by omega, fun ⟨h3, h2, h7⟩ => ?_⟩
    -- q and r would both have two digits, so y = 3, r = 2 and x ≥ 8
    have hq : 2 ≤ x / y := by
      have : x / y ≠ 0 := by intro e; rw [e] at w h7; have : bits 0 = 1 := by decide
                             omega
      have := two_pow_le this
      rw [show bits (x / y) = 2 by omega] at this; exact this
    have hr : 2 ≤ x % y := by
      have : x % y ≠ 0 := by intro e; rw [e] at w h7; have : bits 0 = 1 := by decide
                             omega
      have := two_pow_le this
      rw [show bits (x % y) = 2 by omega] at this; exact this
    have hx := lt_two_pow_bits x
    have hy4 := lt_two_pow_bits y
    rw [h3] at hx; rw [h2] at hy4
    have hl := Nat.mod_lt x (Nat.pos_of_ne_zero hy)
    obtain rfl : y = 3 := by omega
    omega
  · rintro ⟨lo, hi, no⟩
    obtain ⟨β, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
    obtain ⟨κ, rfl⟩ : ∃ k, a = k + β + 1 := ⟨a - β - 1, by omega⟩
    have b0 : bits 0 = 1 := by decide
    have b1 : bits 1 = 1 := by decide
    have ht : 2 ≤ 2 ^ β := by have := Nat.pow_le_pow_right (n := 2) (by decide) (show 1 ≤ β by omega); simpa using this
    have hs : 1 ≤ 2 ^ κ := Nat.two_pow_pos κ
    have hT : 2 ^ (κ + β) = 2 ^ β * 2 ^ κ := by rw [Nat.pow_add, Nat.mul_comm]
    have big : 2 ^ β ≤ 2 ^ β * 2 ^ κ := Nat.le_mul_of_pos_right _ hs
    -- it is enough to name y, q and r
    have give : ∀ y q r, r < y → bits y = β + 1 → 2 ^ β * 2 ^ κ ≤ y * q + r → y * q + r < 2 * (2 ^ β * 2 ^ κ) →
        3 + bits q + bits r = c → ∃ x y, bits x = κ + β + 1 ∧ bits y = β + 1 ∧ 3 + bits (x / y) + bits (x % y) = c :=
      fun y q r hr hy h1 h2 hc => ⟨y * q + r, y, bits_eq (by rw [hT]; exact h1) (by rw [Nat.pow_succ, hT]; omega), hy, by
        rw [(div_of hr).1, (div_of hr).2]; exact hc⟩
    have wt : bits (2 ^ β) = β + 1 := bits_two_pow β
    have wt1 : bits (2 ^ β + 1) = β + 1 := bits_eq (by omega) (by rw [Nat.pow_succ]; omega)
    have ws : bits (2 ^ κ) = κ + 1 := bits_two_pow κ
    by_cases top : c = κ + β + 5
    · by_cases k0 : κ = 0
      · subst k0
        exact give (2 ^ β + 1) 0 (2 ^ β) (by omega) wt1 (by simp) (by simp; omega) (by rw [b0, wt]; omega)
      · have hs2 : 2 ≤ 2 ^ κ := by have := Nat.pow_le_pow_right (n := 2) (by decide) (show 1 ≤ κ by omega); simpa using this
        refine give (2 ^ β + 1) (2 ^ κ) (2 ^ β) (by omega) wt1 (by rw [Nat.add_mul]; omega) ?_ (by rw [ws, wt]; omega)
        -- s + t < s·t, but for s = t = 2
        have four : 4 ≤ 2 ^ β ∨ 4 ≤ 2 ^ κ := by
          rcases (show 2 ≤ β ∨ 2 ≤ κ by omega) with h | h
          · exact .inl (Nat.pow_le_pow_right (n := 2) (by decide) h)
          · exact .inr (Nat.pow_le_pow_right (n := 2) (by decide) h)
        obtain ⟨t, et⟩ : ∃ t, 2 ^ β = t + 2 := ⟨2 ^ β - 2, by omega⟩
        obtain ⟨s, es⟩ : ∃ s, 2 ^ κ = s + 2 := ⟨2 ^ κ - 2, by omega⟩
        have e : (t + 2) * (s + 2) = t * s + 2 * t + 2 * s + 4 := by rw [Nat.add_mul, Nat.mul_add, Nat.mul_add]; omega
        rw [Nat.add_mul, et, es, e]; omega
    · by_cases bottom : c = κ + 4
      · -- only for κ ≥ 1
        have ones : bits (2 ^ (β + 1) - 1) = β + 1 := bits_ones β
        rcases (show κ = 1 ∨ 2 ≤ κ by omega) with k1 | k2
        · subst k1
          refine give (2 ^ (β + 1) - 1) 1 1 ?_ ones ?_ ?_ (by rw [b1]; omega) <;> rw [Nat.pow_succ] <;> omega
        · have hs4 : 4 ≤ 2 ^ κ := Nat.pow_le_pow_right (n := 2) (by decide) k2
          have wq : bits (2 ^ κ - 1) = κ := by obtain ⟨k, rfl⟩ : ∃ k, κ = k + 1 := ⟨κ - 1, by omega⟩
                                               exact bits_ones k
          obtain ⟨t, et⟩ : ∃ t, 2 ^ β = t + 2 := ⟨2 ^ β - 2, by omega⟩
          obtain ⟨s, es⟩ : ∃ s, 2 ^ κ = s + 4 := ⟨2 ^ κ - 4, by omega⟩
          have e : (2 ^ (β + 1) - 1) * (2 ^ κ - 1) = 2 * (t * s) + 6 * t + 3 * s + 9 := by
            rw [Nat.pow_succ, et, es, show (t + 2) * 2 - 1 = 2 * t + 3 by omega, show s + 4 - 1 = s + 3 by omega, Nat.add_mul, Nat.mul_add,
              Nat.mul_add, Nat.mul_assoc]; omega
          have f : 2 ^ β * 2 ^ κ = t * s + 4 * t + 2 * s + 8 := by rw [et, es, Nat.add_mul, Nat.mul_add, Nat.mul_add]; omega
          refine give (2 ^ (β + 1) - 1) (2 ^ κ - 1) 0 ?_ ones ?_ ?_ (by rw [wq, b0]; omega)
          · rw [Nat.pow_succ]; omega
          · rw [e, f]; omega
          · rw [e, f]; omega
      · by_cases five : κ = 0 ∧ c = 5
        · obtain ⟨rfl, rfl⟩ := five
          exact give (2 ^ β) 1 0 (by omega) wt (by simp) (by simp; omega) (by rw [b1, b0])
        · -- 2^β into 2^β·2^κ + r, where r has j digits
          obtain ⟨j, rfl⟩ : ∃ j, c = κ + 5 + j := ⟨c - κ - 5, by omega⟩
          have hj : 2 ^ j < 2 ^ β := Nat.pow_lt_pow_right (by decide) (by omega)
          have hj0 := Nat.two_pow_pos j
          exact give (2 ^ β) (2 ^ κ) (2 ^ j) hj wt (by omega) (by omega) (by rw [ws, bits_two_pow]; omega)


end DivisionWidths

example : ¬ ∃ x y, DivisionWidths.bits x = 3 ∧ DivisionWidths.bits y = 2 ∧
    3 + DivisionWidths.bits (x / y) + DivisionWidths.bits (x % y) = 7 := by
  intro h
  have h' := (DivisionWidths.div_exact (a:=3) (b:=2) (by decide) (by decide) 7).1 h
  exact h'.2.2 ⟨rfl,rfl,rfl⟩
#print axioms DivisionWidths.div_exact
