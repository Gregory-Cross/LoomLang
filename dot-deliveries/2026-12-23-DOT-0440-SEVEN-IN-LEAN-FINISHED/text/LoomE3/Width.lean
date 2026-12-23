import LoomE3.Price
/-
Binary widths, and the proof that the interval each quote reads off the operand widths contains the
width that is really constructed, with both ends attained.
-/
namespace LoomE3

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

/-- A narrower natural is smaller, so unequal widths decide a comparison. -/
theorem compare_width {x y : Nat} (h : bits x < bits y) : x < y := by
  apply Nat.lt_of_not_le
  intro h'
  have := bits_mono h'
  omega

/-- The width of a sum lies in the interval read off the widths of the operands. -/
theorem add_range (x y : Nat) :
    addLo (bits x) (bits y) ≤ bits (x + y) ∧ bits (x + y) ≤ addHi (bits x) (bits y) := by
  constructor
  · have mx := bits_mono (Nat.le_add_right x y)
    have my := bits_mono (Nat.le_add_left y x)
    unfold addLo
    split
    · next h =>
      have hx : x ≠ 0 := by intro e; subst e; exact absurd h.2 (by decide)
      have hy : y ≠ 0 := by
        intro e; subst e
        have := h.1 ▸ h.2
        exact absurd this (by decide)
      have px := two_pow_le hx
      have py := two_pow_le hy
      rw [← h.1] at py
      have e : 2 ^ bits x = 2 ^ (bits x - 1) * 2 := by
        rw [← Nat.pow_succ]; congr 1; omega
      exact lt_bits_of_two_pow_le (by omega)
    · omega
  · unfold addHi
    apply (lt_two_pow_iff_bits_le (by omega)).1
    have hx := Nat.lt_of_lt_of_le (lt_two_pow_bits x)
      (Nat.pow_le_pow_right (n := 2) (by decide) (Nat.le_max_left (bits x) (bits y)))
    have hy := Nat.lt_of_lt_of_le (lt_two_pow_bits y)
      (Nat.pow_le_pow_right (n := 2) (by decide) (Nat.le_max_right (bits x) (bits y)))
    rw [Nat.pow_succ]; omega

/-- The width of a truncated difference lies in the interval read off the widths of the operands. -/
theorem sub_range (x y : Nat) :
    subLo (bits x) (bits y) ≤ bits (x - y) ∧ bits (x - y) ≤ subHi (bits x) (bits y) := by
  have p := bits_pos (x - y)
  have bx := lt_two_pow_bits x
  have bY := lt_two_pow_bits y
  constructor
  · unfold subLo
    split
    · exact p
    · next h =>
      have py := bits_pos y
      have hx : x ≠ 0 := by intro e; subst e; exact h (by simp [bits])
      have px := two_pow_le hx
      have e : 2 ^ (bits x - 1) = 2 ^ (bits x - 2) * 2 := by
        rw [← Nat.pow_succ]; congr 1; omega
      have le : 2 ^ bits y ≤ 2 ^ (bits x - 2) := Nat.pow_le_pow_right (by decide) (by omega)
      have := lt_bits_of_two_pow_le (n := x - y) (k := bits x - 2) (by omega)
      omega
  · unfold subHi
    split
    · next h =>
      have := compare_width h
      rw [Nat.sub_eq_zero_of_le (by omega)]; decide
    · split
      · next h =>
        by_cases hy : y = 0
        · subst hy
          have : bits x = 1 := h
          simp only [Nat.sub_zero]; omega
        · have py := two_pow_le hy
          have q := bits_pos y
          have e : 2 ^ bits y = 2 ^ (bits y - 1) * 2 := by
            rw [← Nat.pow_succ]; congr 1; omega
          rw [h] at bx ⊢
          apply (lt_two_pow_iff_bits_le (by omega)).1
          have : 2 ^ (bits y - 1) ≤ 2 ^ max 1 (bits y - 1) :=
            Nat.pow_le_pow_right (by decide) (by omega)
          omega
      · exact bits_mono (Nat.sub_le x y)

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

/-- The lower end for a sum is attained: by `0 + 0` at widths one and one, otherwise by the least
operands of their widths. -/
theorem addLo_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) :
    ∃ x y, bits x = a ∧ bits y = b ∧ bits (x + y) = addLo a b := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨b, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
  by_cases h1 : a = 0 ∧ b = 0
  · obtain ⟨rfl, rfl⟩ := h1
    exact ⟨0, 0, by decide, by decide, by decide⟩
  refine ⟨2 ^ a, 2 ^ b, bits_two_pow a, bits_two_pow b, ?_⟩
  have ea := Nat.pow_succ 2 a
  have eb := Nat.pow_succ 2 b
  unfold addLo
  split
  · next h =>
    have e : b = a := by omega
    subst e
    rw [← Nat.mul_two, ← Nat.pow_succ]; exact bits_two_pow _
  · next h =>
    rcases Nat.lt_or_gt_of_ne (show a ≠ b by omega) with l | l
    · have := Nat.pow_lt_pow_right (a := 2) (by decide) l
      rw [bits_eq (k := b) (by omega) (by omega)]; omega
    · have := Nat.pow_lt_pow_right (a := 2) (by decide) l
      rw [bits_eq (k := a) (by omega) (by omega)]; omega

/-- The upper end for a sum is attained, by the greatest operands of their widths. -/
theorem addHi_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) :
    ∃ x y, bits x = a ∧ bits y = b ∧ bits (x + y) = addHi a b := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨b, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
  refine ⟨2 ^ (a + 1) - 1, 2 ^ (b + 1) - 1, bits_ones a, bits_ones b, ?_⟩
  have ea := Nat.pow_succ 2 a
  have eb := Nat.pow_succ 2 b
  have pa := Nat.two_pow_pos a
  have pb := Nat.two_pow_pos b
  unfold addHi
  rcases Nat.le_total a b with l | l
  · have := Nat.pow_le_pow_right (n := 2) (by decide) l
    have := Nat.pow_succ 2 (b + 1)
    rw [bits_eq (k := b + 1) (by omega) (by omega)]; omega
  · have := Nat.pow_le_pow_right (n := 2) (by decide) l
    have := Nat.pow_succ 2 (a + 1)
    rw [bits_eq (k := a + 1) (by omega) (by omega)]; omega

/-- The lower end for a difference is attained: least first operand, greatest second operand. -/
theorem subLo_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) :
    ∃ x y, bits x = a ∧ bits y = b ∧ bits (x - y) = subLo a b := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨b, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
  refine ⟨2 ^ a, 2 ^ (b + 1) - 1, bits_two_pow a, bits_ones b, ?_⟩
  have pb := Nat.two_pow_pos b
  have eb := Nat.pow_succ 2 b
  unfold subLo
  split
  · next h =>
    have := Nat.pow_le_pow_right (n := 2) (by decide) (show a ≤ b + 1 by omega)
    have : bits (2 ^ a - (2 ^ (b + 1) - 1)) ≤ 1 :=
      (lt_two_pow_iff_bits_le (Nat.le_refl 1)).1 (by omega)
    have := bits_pos (2 ^ a - (2 ^ (b + 1) - 1))
    omega
  · next h =>
    obtain ⟨c, rfl⟩ : ∃ c, a = c + 1 := ⟨a - 1, by omega⟩
    have := Nat.pow_le_pow_right (n := 2) (by decide) (show b + 1 ≤ c by omega)
    have := Nat.pow_succ 2 c
    rw [bits_eq (k := c) (by omega) (by omega)]; omega

/-- The upper end for a difference is attained: greatest first operand, least second operand. -/
theorem subHi_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) :
    ∃ x y, bits x = a ∧ bits y = b ∧ bits (x - y) = subHi a b := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨b, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
  refine ⟨2 ^ (a + 1) - 1, 2 ^ b, bits_ones a, bits_two_pow b, ?_⟩
  have pb := Nat.two_pow_pos b
  have ea := Nat.pow_succ 2 a
  unfold subHi
  split
  · next h =>
    have := Nat.pow_le_pow_right (n := 2) (by decide) (show a + 1 ≤ b by omega)
    rw [Nat.sub_eq_zero_of_le (by omega)]; decide
  · split
    · next h =>
      have e : b = a := by omega
      subst e
      have e : 2 ^ (b + 1) - 1 - 2 ^ b = 2 ^ b - 1 := by omega
      rw [e]
      cases b with
      | zero => decide
      | succ c => rw [bits_ones]; omega
    · next h =>
      have := Nat.pow_lt_pow_right (a := 2) (by decide) (show b < a by omega)
      exact bits_eq (by omega) (by omega)

/-- The construction of each quote on two naturals lies between its two bounds. -/
theorem quote_range (x y : Nat) (q : Quote)
    (h : q = addQuote x y ∨ q = subQuote x y ∨ q = compareQuote x y) :
    q.lo ≤ q.cons ∧ q.cons ≤ q.hi := by
  rcases h with rfl | rfl | rfl
  · exact add_range x y
  · exact sub_range x y
  · unfold compareQuote
    dsimp only
    split <;> exact ⟨Nat.le_refl _, Nat.le_refl _⟩

/-- The construction of every `prim` event, on any two values, lies between its two bounds. -/
theorem event_range (op : PrimOp) (v w : Value) :
    (primEvent op v w).1.lo ≤ (primEvent op v w).1.cons ∧
      (primEvent op v w).1.cons ≤ (primEvent op v w).1.hi := by
  cases op <;> cases v <;> cases w <;>
    first
    | exact ⟨Nat.le_refl _, Nat.le_refl _⟩
    | exact quote_range _ _ _ (.inl rfl)
    | exact quote_range _ _ _ (.inr (.inl rfl))
    | exact quote_range _ _ _ (.inr (.inr rfl))

end LoomE3
