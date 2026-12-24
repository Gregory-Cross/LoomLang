import Borrow
import LoomE4.Price
borrow "E3/LoomE3/Width.lean" until bits_mono

/-- The leading digit of a natural that is not zero. -/
theorem testBit_top {n : Nat} (h : n ≠ 0) : n.testBit (bits n - 1) = true := by
  have p := bits_pos n
  have e : 2 ^ bits n = 2 ^ (bits n - 1) * 2 := by rw [← Nat.pow_succ]; congr 1; omega
  rw [Nat.testBit_eq_decide_div_mod_eq, decide_eq_true_eq, Nat.div_eq_of_lt_le (k := 1)]
  · have := two_pow_le h; omega
  · have := lt_two_pow_bits n; omega

borrow "E3/LoomE3/Width.lean" from bits_mono until bits_double

/-- If y has more digits than the number bits(x) has, then y is greater than bits(x): the shift leaves nothing of x. -/
theorem bits_lt_of_far {x y : Nat} (h : bits (bits x) < bits y) : bits x < y := compare_width h

borrow "E3/LoomE3/Width.lean" from bits_double until quote_range

/-! ### The bitwise operations and the shifts -/

/-- A conjunction is no wider than its narrower operand, and keeps the leading digit of two equally wide ones. -/
theorem and_range (x y : Nat) :
    andLo (bits x) (bits y) ≤ bits (x &&& y) ∧ bits (x &&& y) ≤ min (bits x) (bits y) := by
  have hx := bits_mono (Nat.and_le_left (n := x) (m := y))
  have hy := bits_mono (Nat.and_le_right (n := x) (m := y))
  have p := bits_pos (x &&& y)
  refine ⟨?_, by omega⟩
  unfold andLo
  split
  · next h =>
    by_cases h1 : bits x = 1
    · omega
    · have hx0 : x ≠ 0 := by intro e; subst e; exact h1 (by decide)
      have hy0 : y ≠ 0 := by intro e; subst e; exact h1 (h.trans (by decide))
      have tx := testBit_top hx0
      have ty := testBit_top hy0
      rw [← h] at ty
      have := Nat.ge_two_pow_of_testBit (x := x &&& y) (i := bits x - 1) (by rw [Nat.testBit_and, tx, ty]; rfl)
      have := lt_bits_of_two_pow_le this
      omega
  · exact p

/-- An inclusive or is as wide as its wider operand. -/
theorem or_width (x y : Nat) : bits (x ||| y) = max (bits x) (bits y) := by
  have hx := bits_mono (Nat.left_le_or (n := x) (m := y))
  have hy := bits_mono (Nat.right_le_or (n := x) (m := y))
  have px := bits_pos x
  have := (lt_two_pow_iff_bits_le (n := x ||| y) (k := max (bits x) (bits y)) (by omega)).1
    (Nat.or_lt_two_pow (Nat.lt_of_lt_of_le (lt_two_pow_bits x) (Nat.pow_le_pow_right (by decide) (Nat.le_max_left ..)))
      (Nat.lt_of_lt_of_le (lt_two_pow_bits y) (Nat.pow_le_pow_right (by decide) (Nat.le_max_right ..))))
  omega

/-- An exclusive or of operands of different widths is as wide as the wider one; of equal widths it loses the leading digit. -/
theorem xor_range (x y : Nat) :
    xorLo (bits x) (bits y) ≤ bits (x ^^^ y) ∧ bits (x ^^^ y) ≤ xorHi (bits x) (bits y) := by
  have p := bits_pos (x ^^^ y)
  have px := bits_pos x
  have py := bits_pos y
  have lx := lt_two_pow_bits x
  have ly := lt_two_pow_bits y
  have top : bits (x ^^^ y) ≤ max (bits x) (bits y) := (lt_two_pow_iff_bits_le (by omega)).1
    (Nat.xor_lt_two_pow (Nat.lt_of_lt_of_le lx (Nat.pow_le_pow_right (by decide) (Nat.le_max_left ..)))
      (Nat.lt_of_lt_of_le ly (Nat.pow_le_pow_right (by decide) (Nat.le_max_right ..))))
  -- the leading digit of the wider operand stands alone
  have one : ∀ u v : Nat, bits v < bits u → bits u ≤ bits (u ^^^ v) := fun u v h => by
    have hu : u ≠ 0 := by intro e; subst e; have := bits_pos v; have : bits 0 = 1 := by decide
                          omega
    have hv : v.testBit (bits u - 1) = false :=
      Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le (lt_two_pow_bits v) (Nat.pow_le_pow_right (by decide) (by omega)))
    have := Nat.ge_two_pow_of_testBit (x := u ^^^ v) (i := bits u - 1) (by rw [Nat.testBit_xor, testBit_top hu, hv]; rfl)
    have := lt_bits_of_two_pow_le this
    omega
  unfold xorLo xorHi
  split
  · next h =>
    refine ⟨p, ?_⟩
    by_cases h1 : bits x = 1
    · omega
    · have hx0 : x ≠ 0 := by intro e; subst e; exact h1 (by decide)
      have hy0 : y ≠ 0 := by intro e; subst e; exact h1 (h.trans (by decide))
      have ty := testBit_top hy0
      rw [← h] at ty
      have low : x ^^^ y < 2 ^ (bits x - 1) := by
        apply Nat.lt_pow_two_of_testBit
        intro i hi
        rw [Nat.testBit_xor]
        by_cases e : i = bits x - 1
        · subst e; rw [testBit_top hx0, ty]; rfl
        · rw [Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le lx (Nat.pow_le_pow_right (by decide) (by omega))),
            Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le ly (Nat.pow_le_pow_right (by decide) (by omega)))]; rfl
      have := (lt_two_pow_iff_bits_le (by omega)).1 low
      omega
  · next h =>
    refine ⟨?_, top⟩
    rcases Nat.lt_or_gt_of_ne h with l | l
    · have := one y x l
      rw [Nat.xor_comm] at this; omega
    · have := one x y l; omega

/-- A left shift adds as many digits as it says, but for a zero, which stays one digit wide. -/
theorem shl_width (x y : Nat) : bits (x <<< y) = if x = 0 then 1 else bits x + y := by
  split
  · next h => subst h; simp [bits]
  · next h =>
    have p := bits_pos x
    have e := Nat.pow_add 2 (bits x - 1) y
    have e' := Nat.pow_add 2 (bits x) y
    rw [Nat.shiftLeft_eq]
    have := bits_eq (n := x * 2 ^ y) (k := bits x - 1 + y)
      (by rw [e]; exact Nat.mul_le_mul_right _ (two_pow_le h))
      (by rw [show bits x - 1 + y + 1 = bits x + y by omega, e']
          exact Nat.mul_lt_mul_of_pos_right (lt_two_pow_bits x) (Nat.two_pow_pos y))
    omega

/-- A right shift takes away as many digits as it says, down to one. -/
theorem shr_width (x y : Nat) : bits (x >>> y) = max 1 (bits x - y) := by
  have p := bits_pos x
  rw [Nat.shiftRight_eq_div_pow]
  by_cases h : bits x ≤ y
  · rw [Nat.div_eq_of_lt (Nat.lt_of_lt_of_le (lt_two_pow_bits x) (Nat.pow_le_pow_right (by decide) h))]
    have : bits 0 = 1 := by decide
    omega
  · by_cases h0 : x = 0
    · subst h0; have : bits 0 = 1 := by decide
      simp only [Nat.zero_div]; omega
    · have := bits_eq (n := x / 2 ^ y) (k := bits x - 1 - y)
        ((Nat.le_div_iff_mul_le (Nat.two_pow_pos y)).2
          (by rw [← Nat.pow_add, show bits x - 1 - y + y = bits x - 1 by omega]; exact two_pow_le h0))
        ((Nat.div_lt_iff_lt_mul (Nat.two_pow_pos y)).2
          (by rw [← Nat.pow_add, show bits x - 1 - y + 1 + y = bits x by omega]; exact lt_two_pow_bits x))
      omega

/-- A number lies between the least and the greatest of its width. -/
theorem least_most (y : Nat) : leastOf (bits y) ≤ y ∧ y ≤ mostOf (bits y) := by
  have := lt_two_pow_bits y
  unfold leastOf mostOf
  refine ⟨?_, by omega⟩
  split
  · exact Nat.zero_le _
  · next h => exact two_pow_le (by intro e; subst e; exact h (by decide))

/-- THEOREM (0 shifted left). Whatever the amount y is, 0 shifted left by y is 0. The row is `shl.zero`, the price (b + 15, 1) with b the
width of y, and both bounds of the construction are 1. -/
theorem shl_zero (y : Nat) : primEvent .shl (.nat 0) (.nat y) = (.known .shlZero (bits y + 15) 1, .nat 0) := by
  have e : (shlQuote 0 y).work = bits y + 15 := by
    show bits 0 + bits y + 1 + 4 * bits (2 * (1 + 2)) + 1 = bits y + 15
    rw [show bits 0 = 1 by decide, show bits (2 * (1 + 2)) = 3 by decide]; omega
  simp only [primEvent, Nat.zero_shiftLeft]
  rw [← e]; rfl

/-- The row says whether the number to be shifted is 0. -/
theorem shl_row (x y : Nat) : (shlQuote x y).row = if x = 0 then .shlZero else .shlNatural := by
  unfold shlQuote; dsimp only; split <;> rfl

/-- In both rows the construction is the width of the result. -/
theorem shl_cons (x y : Nat) : (shlQuote x y).cons = bits (x <<< y) := by
  rw [shl_width]; unfold shlQuote; dsimp only; split <;> rfl

theorem shl_range (x y : Nat) : (shlQuote x y).lo ≤ (shlQuote x y).cons ∧ (shlQuote x y).cons ≤ (shlQuote x y).hi := by
  have ⟨hl, hm⟩ := least_most y
  have p := bits_pos x
  simp only [shlQuote]
  split
  · exact ⟨Nat.le_refl _, Nat.le_refl _⟩
  · dsimp only; omega

theorem shr_range (x y : Nat) : (shrQuote x y).lo ≤ (shrQuote x y).cons ∧ (shrQuote x y).cons ≤ (shrQuote x y).hi := by
  have ⟨hl, hm⟩ := least_most y
  simp only [shrQuote]
  split
  · omega
  · next h =>
    have := bits_lt_of_far (x := x) (y := y) (by omega)
    omega

/-! Both ends of each of these sets occur, for any two widths. -/

theorem bits_zero : bits 0 = 1 := by decide

theorem andLo_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) : ∃ x y, bits x = a ∧ bits y = b ∧ bits (x &&& y) = andLo a b := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨b, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
  refine ⟨2 ^ a, 2 ^ b, bits_two_pow a, bits_two_pow b, ?_⟩
  unfold andLo
  split
  · next h => obtain rfl : a = b := by omega
              rw [Nat.and_self, bits_two_pow]
  · next h =>
              have : 2 ^ a &&& 2 ^ b = 0 := by
                apply Nat.eq_of_testBit_eq
                intro i
                rw [Nat.testBit_and, Nat.testBit_two_pow, Nat.testBit_two_pow, Nat.zero_testBit, ← Bool.decide_and]
                exact decide_eq_false (by omega)
              rw [this, bits_zero]

theorem andHi_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) : ∃ x y, bits x = a ∧ bits y = b ∧ bits (x &&& y) = min a b := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨b, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
  refine ⟨2 ^ (a + 1) - 1, 2 ^ (b + 1) - 1, bits_ones a, bits_ones b, ?_⟩
  have := bits_ones (min a b)
  rw [show min (a + 1) (b + 1) = min a b + 1 by omega, ← this]
  congr 1
  apply Nat.eq_of_testBit_eq
  intro i
  simp only [Nat.testBit_and, Nat.testBit_two_pow_sub_one, ← Bool.decide_and]
  exact decide_eq_decide.2 (by omega)

theorem xorLo_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) : ∃ x y, bits x = a ∧ bits y = b ∧ bits (x ^^^ y) = xorLo a b := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨b, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
  refine ⟨2 ^ a, 2 ^ b, bits_two_pow a, bits_two_pow b, ?_⟩
  have h := xor_range (2 ^ a) (2 ^ b)
  rw [bits_two_pow, bits_two_pow] at h
  unfold xorLo xorHi at *
  split
  · next e => obtain rfl : a = b := by omega
              rw [Nat.xor_self, bits_zero]
  · next e => simp only [e, ite_false] at h; omega

theorem xorHi_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) : ∃ x y, bits x = a ∧ bits y = b ∧ bits (x ^^^ y) = xorHi a b := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨b, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
  by_cases e : a = b
  · subst e
    -- the leading digit alone, against all ones: every lower digit is left
    refine ⟨2 ^ (a + 1) - 1, 2 ^ a, bits_ones a, bits_two_pow a, ?_⟩
    have : (2 ^ (a + 1) - 1) ^^^ 2 ^ a = 2 ^ a - 1 := by
      apply Nat.eq_of_testBit_eq
      intro i
      rw [Nat.testBit_xor, Nat.testBit_two_pow_sub_one, Nat.testBit_two_pow, Nat.testBit_two_pow_sub_one]
      by_cases h : a = i
      · subst h; simp
      · have : (i < a + 1) = (i < a) := propext (by omega)
        simp [h, this]
    rw [this]
    simp only [xorHi, ite_true]
    cases a with
    | zero => decide
    | succ a => rw [bits_ones]; omega
  · refine ⟨2 ^ a, 2 ^ b, bits_two_pow a, bits_two_pow b, ?_⟩
    have h := xor_range (2 ^ a) (2 ^ b)
    rw [bits_two_pow, bits_two_pow] at h
    have e : ¬ a + 1 = b + 1 := by omega
    simp only [xorLo, xorHi, e, ite_false] at *
    omega

/-- The least and the greatest number of a width have that width. -/
theorem bits_least_most {b : Nat} (hb : 1 ≤ b) : bits (leastOf b) = b ∧ bits (mostOf b) = b := by
  obtain ⟨b, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
  refine ⟨?_, bits_ones b⟩
  unfold leastOf
  split
  · next h => rw [h]; exact bits_zero
  · exact bits_two_pow b

/-- For a left shift of a positive number the greatest width comes from the greatest amount, the least from the least amount. -/
theorem shl_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) :
    (∃ x y, x ≠ 0 ∧ bits x = a ∧ bits y = b ∧ bits (x <<< y) = (shlQuote x y).lo) ∧
      ∃ x y, x ≠ 0 ∧ bits x = a ∧ bits y = b ∧ bits (x <<< y) = (shlQuote x y).hi := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨hl, hm⟩ := bits_least_most hb
  have p : (2 : Nat) ^ a ≠ 0 := Nat.ne_of_gt (Nat.two_pow_pos a)
  exact ⟨⟨2 ^ a, leastOf b, p, bits_two_pow a, hl, by rw [shl_width]; simp only [shlQuote, p, ite_false, bits_two_pow, hl]⟩,
    2 ^ a, mostOf b, p, bits_two_pow a, hm, by rw [shl_width]; simp only [shlQuote, p, ite_false, bits_two_pow, hm]⟩

/-- For a right shift the least width comes from the greatest amount and the greatest from the least. -/
theorem shr_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) :
    (∃ x y, bits x = a ∧ bits y = b ∧ bits (x >>> y) = (shrQuote x y).lo) ∧
      ∃ x y, bits x = a ∧ bits y = b ∧ bits (x >>> y) = (shrQuote x y).hi := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨hl, hm⟩ := bits_least_most hb
  have far : ∀ y, bits y = b → ¬ b ≤ bits (a + 1) → max 1 (a + 1 - y) = 1 := fun y hy h => by
    have := compare_width (x := a + 1) (y := y) (by omega); omega
  refine ⟨⟨2 ^ a, mostOf b, bits_two_pow a, hm, ?_⟩, 2 ^ a, leastOf b, bits_two_pow a, hl, ?_⟩ <;>
    rw [shr_width] <;> simp only [shrQuote, bits_two_pow, hl, hm] <;> split
  · rfl
  · next h => exact far _ hm h
  · rfl
  · next h => exact far _ hl h

/-- The certificate of a hopeless left shift of a positive number. If the amount has two digits more than the work at hand is wide, then the work is
short of 2^(b−1), and so of the price. So a run that is told no price is refused for the same reason as the run here. -/
theorem shl_certified {x y W : Nat} (hx : x ≠ 0) (h : bits W + 2 ≤ bits y) : W < 2 ^ (bits y - 1) ∧ 2 ^ (bits y - 1) < (shlQuote x y).work := by
  have h₁ := lt_two_pow_bits W
  have h₂ := Nat.pow_le_pow_right (n := 2) (by decide) (show bits W ≤ bits y - 1 by omega)
  have e : 2 ^ bits y = 2 ^ (bits y - 1) * 2 := by rw [← Nat.pow_succ]; congr 1; omega
  have p := Nat.two_pow_pos (bits y - 1)
  refine ⟨by omega, ?_⟩
  simp only [shlQuote, hx, ite_false, mostOf]; omega

/-! ### The product -/

theorem lt_two_pow_mul {x y : Nat} : x * y < 2 ^ (bits x + bits y) := by
  rw [Nat.pow_add]
  exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_right _ (Nat.le_of_lt (lt_two_pow_bits x)))
    (Nat.mul_lt_mul_of_pos_left (lt_two_pow_bits y) (Nat.two_pow_pos _))

theorem one_digit {x : Nat} (h : bits x = 1) : x = 0 ∨ x = 1 := by
  have := lt_two_pow_bits x; rw [h] at this; omega

/-- A product has as many digits as both factors together or one less; with a factor of one digit it is 0 or the other factor. -/
theorem mul_range (x y : Nat) : mulLo (bits x) (bits y) ≤ bits (x * y) ∧ bits (x * y) ≤ mulHi (bits x) (bits y) := by
  have px := bits_pos x
  have py := bits_pos y
  have p := bits_pos (x * y)
  have b0 : bits 0 = 1 := by decide
  unfold mulLo mulHi
  split
  · next h =>
    refine ⟨p, ?_⟩
    rcases (show bits x = 1 ∨ bits y = 1 by omega) with e | e
    · rcases one_digit e with rfl | rfl
      · rw [Nat.zero_mul]; omega
      · rw [Nat.one_mul]; omega
    · rcases one_digit e with rfl | rfl
      · rw [Nat.mul_zero]; omega
      · rw [Nat.mul_one]; omega
  · next h =>
    refine ⟨?_, (lt_two_pow_iff_bits_le (by omega)).1 lt_two_pow_mul⟩
    have hx : x ≠ 0 := by rintro rfl; omega
    have hy : y ≠ 0 := by rintro rfl; omega
    have := lt_bits_of_two_pow_le (n := x * y) (k := (bits x - 1) + (bits y - 1))
      (by rw [Nat.pow_add]; exact Nat.mul_le_mul (two_pow_le hx) (two_pow_le hy))
    omega

/-- Both ends of these sets occur, for any two widths. -/
theorem mul_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) :
    (∃ x y, bits x = a ∧ bits y = b ∧ bits (x * y) = mulLo a b) ∧ ∃ x y, bits x = a ∧ bits y = b ∧ bits (x * y) = mulHi a b := by
  obtain ⟨a, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
  obtain ⟨b, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
  have b1 : bits 1 = 1 := by decide
  constructor
  · by_cases h : a = 0 ∨ b = 0
    · rcases h with rfl | rfl
      · exact ⟨0, 2 ^ b, bits_zero, bits_two_pow b, by rw [Nat.zero_mul, bits_zero]; unfold mulLo; split <;> omega⟩
      · exact ⟨2 ^ a, 0, bits_two_pow a, bits_zero, by rw [Nat.mul_zero, bits_zero]; unfold mulLo; split <;> omega⟩
    · refine ⟨2 ^ a, 2 ^ b, bits_two_pow a, bits_two_pow b, ?_⟩
      rw [← Nat.pow_add, bits_two_pow]; unfold mulLo; split <;> omega
  · by_cases h : a = 0 ∨ b = 0
    · rcases h with rfl | rfl
      · exact ⟨1, 2 ^ b, b1, bits_two_pow b, by rw [Nat.one_mul, bits_two_pow]; unfold mulHi; split <;> omega⟩
      · exact ⟨2 ^ a, 1, bits_two_pow a, b1, by rw [Nat.mul_one, bits_two_pow]; unfold mulHi; split <;> omega⟩
    · -- all ones on both sides: at least 3·2^(a−1) times 3·2^(b−1), which is 9·2^(a+b−2)
      refine ⟨2 ^ (a + 1) - 1, 2 ^ (b + 1) - 1, bits_ones a, bits_ones b, ?_⟩
      have r := mul_range (2 ^ (a + 1) - 1) (2 ^ (b + 1) - 1)
      rw [bits_ones, bits_ones] at r
      have hi : mulHi (a + 1) (b + 1) = a + b + 2 := by unfold mulHi; split <;> omega
      rw [hi] at r ⊢
      obtain ⟨c, rfl⟩ : ∃ k, a = k + 1 := ⟨a - 1, by omega⟩
      obtain ⟨d, rfl⟩ : ∃ k, b = k + 1 := ⟨b - 1, by omega⟩
      have e₁ : 3 * 2 ^ c ≤ 2 ^ (c + 1 + 1) - 1 := by have := Nat.two_pow_pos c; rw [Nat.pow_succ, Nat.pow_succ]; omega
      have e₂ : 3 * 2 ^ d ≤ 2 ^ (d + 1 + 1) - 1 := by have := Nat.two_pow_pos d; rw [Nat.pow_succ, Nat.pow_succ]; omega
      have big := lt_bits_of_two_pow_le (n := (2 ^ (c + 1 + 1) - 1) * (2 ^ (d + 1 + 1) - 1)) (k := c + d + 3) (by
        refine Nat.le_trans ?_ (Nat.mul_le_mul e₁ e₂)
        have : 3 * 2 ^ c * (3 * 2 ^ d) = 9 * 2 ^ (c + d) := by rw [Nat.pow_add]; simp only [Nat.mul_assoc, Nat.mul_left_comm, Nat.mul_comm]
        rw [this, Nat.pow_add]; omega)
      omega

/-! ### Quotient and remainder -/

/-- THEOREM (the division is right). For all naturals: x = y·q + r; for y > 0 the remainder is below y and no other pair does both;
for y = 0 the quotient is 0 and the remainder x. -/
theorem divmod_right (x y : Nat) :
    divmodOf x y = .tuple [.nat (x / y), .nat (x % y)] ∧ x = y * (x / y) + x % y ∧
      (0 < y → x % y < y ∧ ∀ q r, x = y * q + r → r < y → q = x / y ∧ r = x % y) ∧ (y = 0 → x / y = 0 ∧ x % y = x) := by
  refine ⟨rfl, (Nat.div_add_mod x y).symm, fun h => ⟨Nat.mod_lt x h, fun q r e hr => ?_⟩, fun h => by subst h; simp⟩
  subst e
  exact ⟨by rw [Nat.mul_add_div h, Nat.div_eq_of_lt hr, Nat.add_zero], by rw [Nat.mul_add_mod, Nat.mod_eq_of_lt hr]⟩

/-- A dividend with fewer digits than the divisor is its own remainder. -/
theorem div_short {x y : Nat} (h : bits x < bits y) : x / y = 0 ∧ x % y = x :=
  have := compare_width h
  ⟨Nat.div_eq_of_lt this, Nat.mod_eq_of_lt this⟩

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

/-- THEOREM. In every row with a positive divisor the construction is 3 and the widths of the two numbers; with a zero divisor it is 3. -/
theorem divmod_cons (x y : Nat) : (divmodQuote x y).cons = if y = 0 then 3 else 3 + bits (x / y) + bits (x % y) := by
  unfold divmodQuote
  dsimp only
  split
  · rfl
  · split
    · next h => have := div_short h; rw [this.1, this.2]; simp only [Quote.known, bits_zero]; omega
    · rfl

/-- The construction of a division lies between the bounds that a refusal shows. -/
theorem divmod_range (x y : Nat) : (divmodQuote x y).lo ≤ (divmodQuote x y).cons ∧ (divmodQuote x y).cons ≤ (divmodQuote x y).hi := by
  unfold divmodQuote
  dsimp only
  split
  · exact ⟨Nat.le_refl _, Nat.le_refl _⟩
  · next hy =>
    split
    · exact ⟨Nat.le_refl _, Nat.le_refl _⟩
    · next h =>
      have w := div_width (x := x) hy (by omega)
      have := bits_pos (x / y)
      have := bits_pos (x % y)
      dsimp only
      refine ⟨?_, by omega⟩
      split
      · next h1 =>
        obtain rfl : y = 1 := by rcases one_digit h1 with e | e
                                 · exact absurd e hy
                                 · exact e
        rw [Nat.div_one, Nat.mod_one, bits_zero]; omega
      · by_cases s : bits y < bits x
        · have := div_width_low hy s; omega
        · omega

/-- Every `prim` event costs work. -/
theorem prim_work (op : PrimOp) (v w : Value) : 1 ≤ (primEvent op v w).1.work := by
  cases op <;> cases v <;> cases w <;> try exact Nat.le_add_left 1 _
  all_goals
    rename_i x y
    have := bits_pos x
    simp only [primEvent, compareQuote, shlQuote, shrQuote, mulQuote, divmodQuote]
    first
      | omega
      | (split <;> simp only [Quote.known] <;> omega)
      | (split
         · simp only [Quote.known]; omega
         · split <;> simp only [Quote.known] <;> omega)

/-- The construction of each quote on two naturals lies between its two bounds. -/
theorem quote_range (x y : Nat) (q : Quote)
    (h : q = addQuote x y ∨ q = subQuote x y ∨ q = compareQuote x y ∨ q = andQuote x y ∨ q = orQuote x y ∨ q = xorQuote x y ∨
      q = shlQuote x y ∨ q = shrQuote x y ∨ q = mulQuote x y ∨
      q = divmodQuote x y) :
    q.lo ≤ q.cons ∧ q.cons ≤ q.hi := by
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact add_range x y
  · exact sub_range x y
  · unfold compareQuote
    dsimp only
    split <;> exact ⟨Nat.le_refl _, Nat.le_refl _⟩
  · exact and_range x y
  · exact ⟨Nat.le_of_eq (or_width x y).symm, Nat.le_of_eq (or_width x y)⟩
  · exact xor_range x y
  · exact shl_range x y
  · exact shr_range x y
  · exact mul_range x y
  · exact divmod_range x y

/-- The construction of every `prim` event, on any two values, lies between its two bounds. -/
theorem event_range (op : PrimOp) (v w : Value) :
    (primEvent op v w).1.lo ≤ (primEvent op v w).1.cons ∧
      (primEvent op v w).1.cons ≤ (primEvent op v w).1.hi := by
  cases op <;> cases v <;> cases w <;>
    first
    | exact ⟨Nat.le_refl _, Nat.le_refl _⟩
    | exact quote_range _ _ _ (.inl rfl)
    | exact quote_range _ _ _ (.inr (.inl rfl))
    | exact quote_range _ _ _ (.inr (.inr (.inl rfl)))
    | exact quote_range _ _ _ (.inr (.inr (.inr (.inl rfl))))
    | exact quote_range _ _ _ (.inr (.inr (.inr (.inr (.inl rfl)))))
    | exact quote_range _ _ _ (.inr (.inr (.inr (.inr (.inr (.inl rfl))))))
    | exact quote_range _ _ _ (.inr (.inr (.inr (.inr (.inr (.inr (.inl rfl)))))))
    | exact quote_range _ _ _ (.inr (.inr (.inr (.inr (.inr (.inr (.inr (.inl rfl))))))))
    | exact quote_range _ _ _ (.inr (.inr (.inr (.inr (.inr (.inr (.inr (.inr (.inl rfl)))))))))
    | exact quote_range _ _ _ (.inr (.inr (.inr (.inr (.inr (.inr (.inr (.inr (.inr rfl)))))))))

end LoomE4
