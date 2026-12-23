import LoomE4.Width
/-
PROPOSED. The constructions that a funded division can have, exactly: the proof of owner/SHARPER-S.md of the page's delivery, in Lean.
Nothing in the Lean text of edition 4 uses this file. It is for the owner's choice of a sharper range: `divmodQuote` would then take
`sharperLo` for its `lo`, and `sharper_attained` says that this bound can't be better.
-/
namespace LoomE4

/-- The least construction of a division by a number of b digits, for a dividend of a ≥ b digits. -/
def sharperLo (a b : Nat) : Nat := if b = 1 then a + 4 else max 5 (a - b + 4)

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

/-- A division put together from its answer. -/
theorem div_of {q r y : Nat} (h : r < y) : (y * q + r) / y = q ∧ (y * q + r) % y = r :=
  have := (divmod_right (y * q + r) y).2.2.1 (by omega)
  have := this.2 q r rfl h
  ⟨this.1.symm, this.2.symm⟩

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

/-- The construction of every division with a positive divisor of no more digits lies between `sharperLo` and a + 4. -/
theorem sharper_range {x y : Nat} (hy : y ≠ 0) (h : bits y ≤ bits x) :
    sharperLo (bits x) (bits y) ≤ (divmodQuote x y).cons ∧ (divmodQuote x y).cons ≤ bits x + 4 := by
  have r := divmod_range x y
  have c := divmod_cons x y
  rw [ite_eq_right hy] at c
  have hs : ¬ bits x < bits y := by omega
  simp only [divmodQuote, hy, hs, ite_false] at r c ⊢
  refine ⟨?_, r.2⟩
  unfold sharperLo
  split
  · next h1 => simpa only [h1, ite_true] using r.1
  · next h1 =>
    have := bits_pos y
    exact ((div_exact (by omega) h _).1 ⟨x, y, rfl, rfl, rfl⟩).1

/-- Both ends of the sharper range occur for any two widths a ≥ b, but for the upper one at a = 3, b = 2. -/
theorem sharper_attained {a b : Nat} (hb : 1 ≤ b) (hab : b ≤ a) :
    (∃ x y, y ≠ 0 ∧ bits x = a ∧ bits y = b ∧ (divmodQuote x y).cons = sharperLo a b) ∧
      (¬ (a = 3 ∧ b = 2) → ∃ x y, y ≠ 0 ∧ bits x = a ∧ bits y = b ∧ (divmodQuote x y).cons = a + 4) := by
  have b0 : bits 0 = 1 := by decide
  by_cases h1 : b = 1
  · subst h1
    obtain ⟨k, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
    have : ∃ x y, y ≠ 0 ∧ bits x = k + 1 ∧ bits y = 1 ∧ (divmodQuote x y).cons = k + 1 + 4 :=
      ⟨2 ^ k, 1, by decide, bits_two_pow k, by decide, by
        rw [divmod_cons, Nat.div_one, Nat.mod_one, bits_two_pow, b0]; simp only [Nat.one_ne_zero, ite_false]; omega⟩
    exact ⟨this, fun _ => this⟩
  · have from_ : ∀ c, (∃ x y, bits x = a ∧ bits y = b ∧ 3 + bits (x / y) + bits (x % y) = c) →
        ∃ x y, y ≠ 0 ∧ bits x = a ∧ bits y = b ∧ (divmodQuote x y).cons = c := fun c ⟨x, y, hx, hy, hc⟩ => by
      have hy0 : y ≠ 0 := by rintro rfl; omega
      exact ⟨x, y, hy0, hx, hy, by rw [divmod_cons, ite_eq_right hy0]; exact hc⟩
    refine ⟨from_ _ ((div_exact (by omega) hab _).2 ?_), fun no => from_ _ ((div_exact (by omega) hab _).2 ?_)⟩
    · simp only [sharperLo, h1, ite_false]; omega
    · omega

end LoomE4
