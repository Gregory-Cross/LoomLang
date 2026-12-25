import Shelf4.Rows.Whole
/-
The words of program 17 said with nothing but sums, division and remainder: digit i of a is a / 2^i % 2.
Nothing else in this folder uses them; the audit states the theorems with them, so that `dot` and `combine` needn't be believed.
-/
namespace RowsMath

/-- The digits that r and x have in common below place n, counted. -/
def common (n r x : Nat) : Nat := ((List.range n).map fun i => r / 2 ^ i % 2 * (x / 2 ^ i % 2)).sum

/-- How many of the rows that w marks have a 1 at place i. -/
def marked (rs : List Nat) (w i : Nat) : Nat := ((List.range rs.length).map fun j => w / 2 ^ j % 2 * (rs[j]?.getD 0 / 2 ^ i % 2)).sum

theorem digit (a i : Nat) : a / 2 ^ i % 2 = if a.testBit i then 1 else 0 := by
  rw [Nat.testBit_eq_decide_div_mod_eq]; by_cases h : a / 2 ^ i % 2 = 1 <;> simp [h]; omega

theorem odd_add (a b : Nat) : decide ((a + b) % 2 = 1) = (decide (a % 2 = 1) ^^ decide (b % 2 = 1)) := by
  rcases Nat.mod_two_eq_zero_or_one a with h | h <;> rcases Nat.mod_two_eq_zero_or_one b with h' | h' <;> simp [Nat.add_mod, h, h']

theorem dot_plain (n r x : Nat) : dot n r x = decide (common n r x % 2 = 1) := by
  induction n with
  | zero => simp [dot, common]
  | succ n ih =>
    have h : common (n + 1) r x = common n r x + r / 2 ^ n % 2 * (x / 2 ^ n % 2) := by simp [common, List.range_succ]
    rw [dot, ih, h, odd_add, digit, digit]
    cases r.testBit n <;> cases x.testBit n <;> rfl

theorem row_plain (n r x : Nat) : dot n r x = r.testBit n ↔ common n r x % 2 = r / 2 ^ n % 2 := by
  rw [dot_plain, digit]; cases r.testBit n <;> simp

theorem marked_cons (r : Nat) (rs : List Nat) (w i : Nat) :
    marked (r :: rs) w i = w / 2 ^ 0 % 2 * (r / 2 ^ i % 2) + marked rs (w >>> 1) i := by
  have h (j : Nat) : w >>> 1 / 2 ^ j = w / 2 ^ (j + 1) := by
    rw [Nat.shiftRight_eq_div_pow, Nat.div_div_eq_div_mul, ← Nat.pow_add, Nat.add_comm]
  simp only [marked, List.length_cons, List.range_succ_eq_map, List.map_cons, List.map_map, List.sum_cons, List.getElem?_cons_zero, Option.getD_some]
  congr 2; apply List.map_congr_left; intro j _; simp only [Function.comp, List.getElem?_cons_succ, h, Nat.succ_eq_add_one]

theorem combine_digit (rs : List Nat) (w i : Nat) : (combine rs w).testBit i = decide (marked rs w i % 2 = 1) := by
  induction rs generalizing w with
  | nil => simp [combine, marked]
  | cons r rs ih =>
    rw [combine, Nat.testBit_xor, ih, marked_cons, odd_add, digit, digit]
    cases w.testBit 0 <;> cases h : r.testBit i <;> simp [h]

theorem combine_lt (n : Nat) (rs : List Nat) (hv : ∀ r ∈ rs, r < 2 ^ n) (w : Nat) : combine rs w < 2 ^ n := by
  induction rs generalizing w with
  | nil => exact Nat.two_pow_pos n
  | cons r rs ih =>
    refine Nat.xor_lt_two_pow ?_ (ih (fun q h => hv q (.tail _ h)) _)
    split
    · exact hv r (.head _)
    · exact Nat.two_pow_pos n

/-- The marked rows add up to 0 = 1: an even number of ones at each unknown, an odd one on the right. -/
theorem combine_plain (n : Nat) (rs : List Nat) (hv : ∀ r ∈ rs, r < 2 ^ (n + 1)) (w : Nat) :
    combine rs w = 2 ^ n ↔ (∀ i, i < n → marked rs w i % 2 = 0) ∧ marked rs w n % 2 = 1 := by
  have hb (i : Nat) : (combine rs w).testBit i = (2 ^ n).testBit i ↔ (marked rs w i % 2 = 1 ↔ n = i) := by
    rw [combine_digit, Nat.testBit_two_pow]; exact decide_eq_decide
  constructor
  · intro h
    have h' (i : Nat) := (hb i).1 (by rw [h])
    exact ⟨fun i hi => by have := h' i; omega, (h' n).2 rfl⟩
  · rintro ⟨h0, h1⟩
    apply Nat.eq_of_testBit_eq
    intro i
    rcases Nat.lt_trichotomy i n with h | h | h
    · exact (hb i).2 (by have := h0 i h; omega)
    · subst h; exact (hb _).2 (by simp [h1])
    · rw [Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le (combine_lt _ rs hv w) (Nat.pow_le_pow_right (by decide) h)), Nat.testBit_two_pow]
      simp; omega
end RowsMath
