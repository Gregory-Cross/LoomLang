import LoomE3.Integers.Widths
/-
The other operations, by cases of the signs on the magnitudes as the page has them, and their
agreement with `Int`.
-/
namespace LoomE3.Integers
open Number

/-- |x| − |y| with the sign `neg` if |y| ≤ |x|, else |y| − |x| with the other sign.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "With unlike signs the magnitudes are subtracted, and the sign is that of the larger one." -/
def difference (neg : Bool) (X Y : Nat) : Number :=
  if Y ≤ X then signed neg (X - Y) else signed (!neg) (Y - X)

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "With like signs the magnitudes are added and the sign is kept." -/
def iadd (x y : Number) : Number :=
  if x.isNegative = y.isNegative then signed x.isNegative (x.magnitude + y.magnitude)
  else difference x.isNegative x.magnitude y.magnitude

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "The sign of `isub` goes by the kinds: 3 − 0 is `isub.difference`, −3 − 0 is `isub.sum`." -/
def isub (x y : Number) : Number :=
  if x.isNegative = y.isNegative then difference x.isNegative x.magnitude y.magnitude
  else signed x.isNegative (x.magnitude + y.magnitude)

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "The sign follows from the kinds, but a product 0 is the natural 0, which the size pass shows." -/
def imul (x y : Number) : Number :=
  signed (x.isNegative != y.isNegative) (x.magnitude * y.magnitude)

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "| `ineg` | −x; 0 gives 0 |" -/
def ineg (x : Number) : Number := signed (!x.isNegative) x.magnitude

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "`iabs` always gives a natural." -/
def iabs (x : Number) : Number := natural x.magnitude

/-- Two magnitudes: by width, and at equal widths by the digits from the top. -/
def compareMagnitudes (X Y : Nat) : Ordering :=
  if bits X < bits Y then .lt
  else if bits Y < bits X then .gt
  else compareDown (digitsOf (bits X) X) (digitsOf (bits Y) Y)

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "Unlike signs or different widths decide by header. Else the digits are scanned from the top, one step for each digit of both, 2m as in E4; between two negatives the larger magnitude is the smaller number." -/
def icompare (x y : Number) : Ordering :=
  if x.isNegative = y.isNegative then
    if x.isNegative then (compareMagnitudes x.magnitude y.magnitude).swap
    else compareMagnitudes x.magnitude y.magnitude
  else if x.isNegative then .lt else .gt

theorem value_difference (neg : Bool) (X Y : Nat) :
    (difference neg X Y).value = if neg then (Y : Int) - X else (X : Int) - Y := by
  unfold difference
  split <;> rw [value_signed] <;> cases neg <;>
    simp only [Bool.not_false, Bool.not_true, Bool.false_eq_true, ite_true, ite_false] <;> omega

/-- **`iadd` is +.** -/
theorem iadd_right (x y : Number) : (iadd x y).value = x.value + y.value := by
  unfold iadd
  rw [value_eq x, value_eq y]
  cases x.isNegative <;> cases y.isNegative <;>
    simp only [value_signed, value_difference, Bool.false_eq_true, Bool.true_eq_false, ite_true,
      ite_false] <;> omega

/-- **`isub` is −.** -/
theorem isub_right (x y : Number) : (isub x y).value = x.value - y.value := by
  unfold isub
  rw [value_eq x, value_eq y]
  cases x.isNegative <;> cases y.isNegative <;>
    simp only [value_signed, value_difference, Bool.false_eq_true, Bool.true_eq_false, ite_true,
      ite_false] <;> omega

/-- **`imul` is ·.** -/
theorem imul_right (x y : Number) : (imul x y).value = x.value * y.value := by
  unfold imul
  rw [value_signed, value_eq x, value_eq y]
  cases x.isNegative <;> cases y.isNegative <;> simp [Int.neg_mul, Int.mul_neg]

/-- **`ineg` is the opposite.** -/
theorem ineg_right (x : Number) : (ineg x).value = -x.value := by
  unfold ineg
  rw [value_signed, value_eq x]
  cases x.isNegative <;> simp

/-- **`iabs` is the absolute value,** and a natural. -/
theorem iabs_right (x : Number) :
    (iabs x).value = (x.value.natAbs : Int) ∧ (iabs x).isNegative = false :=
  ⟨by rw [iabs, value_natural, magnitude_eq], rfl⟩

private theorem int_compare (a b : Int) :
    compare a b = if a < b then .lt else if a = b then .eq else .gt := rfl

private theorem nat_compare (a b : Nat) :
    compare a b = if a < b then .lt else if a = b then .eq else .gt := rfl

/-- The magnitudes are compared rightly by width, then by digits from the top. -/
theorem compare_magnitudes (X Y : Nat) : compareMagnitudes X Y = compare X Y := by
  unfold compareMagnitudes
  split
  · next h => exact (Nat.compare_eq_lt.2 (compare_width h)).symm
  · split
    · next h => exact (Nat.compare_eq_gt.2 (compare_width h)).symm
    · rw [compareDown_eq _ _ (by simp only [length_digitsOf]; omega), val_divisor, val_divisor]

/-- **`icompare` is the order of the integers.** -/
theorem icompare_right (x y : Number) : icompare x y = compare x.value y.value := by
  unfold icompare
  simp only [compare_magnitudes]
  cases x <;> cases y <;>
    simp only [isNegative, magnitude, value, int_compare, nat_compare, Bool.false_eq_true,
      Bool.true_eq_false, ite_true, ite_false]
  all_goals
    repeat' split
  all_goals first | rfl | omega

/-- 0 tells the naturals from the negatives, without looking at a digit.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "`icompare` with 0 tells whether z is a negative." -/
theorem icompare_zero (x : Number) : icompare x (natural 0) = .lt ↔ x.isNegative = true := by
  rw [icompare_right, isNegative_iff, int_compare, value_natural]
  repeat' split
  all_goals simp
  all_goals omega

/-! ## Widths of the results: c ≤ R in the rows of I-c -/

theorem width_difference_le (neg : Bool) (X Y : Nat) :
    (difference neg X Y).width ≤ max (bits X) (bits Y) := by
  unfold difference
  split <;> rw [width_signed]
  · exact (bits_sub_le X Y).1
  · exact (bits_sub_le X Y).2

/-- Rows `iadd.sum` (like signs) and `iadd.difference` (unlike). -/
theorem width_iadd_le (x y : Number) : (iadd x y).width ≤
    if x.isNegative = y.isNegative then max x.width y.width + 1 else max x.width y.width := by
  unfold iadd
  split
  · rw [width_signed]; exact bits_add_le _ _
  · exact width_difference_le _ _ _

/-- Rows `isub.difference` (like signs) and `isub.sum` (unlike). -/
theorem width_isub_le (x y : Number) : (isub x y).width ≤
    if x.isNegative = y.isNegative then max x.width y.width else max x.width y.width + 1 := by
  unfold isub
  split
  · exact width_difference_le _ _ _
  · rw [width_signed]; exact bits_add_le _ _

/-- Row `imul.integer`. -/
theorem width_imul_le (x y : Number) : (imul x y).width ≤ x.width + y.width := by
  rw [imul, width_signed]; exact bits_mul_le _ _

/-- Rows `ineg.integer` and `iabs.integer`: c = a. -/
theorem width_ineg_iabs (x : Number) : (ineg x).width = x.width ∧ (iabs x).width = x.width :=
  ⟨by rw [ineg, width_signed]; rfl, rfl⟩

/-! ## −0 can't arise

Every result is a `Number`, so `no_negative_zero` covers all. Here is where each operation meets 0. -/

/-- A result with value 0 is the natural 0: x + (−x), x − x, x · 0, −0 and |0|. -/
theorem zero_results (x : Number) :
    iadd x (ineg x) = natural 0 ∧ isub x x = natural 0 ∧ imul x (natural 0) = natural 0 ∧
      imul (natural 0) x = natural 0 ∧ ineg (natural 0) = natural 0 ∧
      iabs (natural 0) = natural 0 := by
  refine ⟨?_, ?_, ?_, ?_, rfl, rfl⟩ <;> apply (one_zero _).1
  · rw [iadd_right, ineg_right]; omega
  · rw [isub_right]; omega
  · rw [imul_right, value_natural]; simp
  · rw [imul_right, value_natural]; simp

/-- A quotient is the natural 0 exactly for 0 ≤ x < |y|, and never a negative of magnitude 0. -/
theorem quotient_zero_iff (x y : Number) (hy : y.value ≠ 0) :
    (quotRem x y).1 = natural 0 ↔ 0 ≤ x.value ∧ x.value < (y.value.natAbs : Int) := by
  have h := quotRem_right x y hy
  constructor
  · intro e
    have i := h.identity
    rw [e, value_natural] at i
    have := h.nonneg
    have := h.below
    simp at i; omega
  · intro ⟨lo, hi⟩
    exact ((quotRem_right x y hy).unique (q' := natural 0) (r' := x)
      ⟨by simp [value_natural], lo, hi⟩).1

/-! ## The examples of I-i: row, answer, and c -/

private abbrev neg (m : Nat) (pos : 1 ≤ m := by decide) : Number := negative m pos

example : iadd (natural 3) (natural 5) = natural 8 ∧ iadd (neg 3) (neg 5) = neg 8 ∧
    iadd (natural 3) (neg 5) = neg 2 ∧ iadd (neg 3) (natural 3) = natural 0 ∧
    isub (natural 3) (natural 5) = neg 2 ∧ isub (natural 3) (neg 5) = natural 8 ∧
    imul (neg 6) (natural 7) = neg 42 ∧ imul (neg 6) (natural 0) = natural 0 ∧
    ineg (natural 5) = neg 5 ∧ iabs (neg 5) = natural 5 ∧ ineg (natural 0) = natural 0 := by decide

example : icompare (neg 3) (natural 5) = .lt ∧ icompare (neg 3) (neg 5) = .gt ∧
    icompare (neg 6) (neg 5) = .lt := by decide

/-- Row, pair and c. -/
private def shown (x y : Number) : DivRow × (Number × Number) × Nat :=
  (divRow x y, quotRem x y, pairCells (quotRem x y))

example : shown (natural 13) (natural 3) = (.funded, (natural 4, natural 1), 7) ∧
    shown (natural 13) (neg 3) = (.funded, (neg 4, natural 1), 7) ∧
    shown (neg 13) (natural 3) = (.fundedNegative, (neg 5, natural 2), 8) ∧
    shown (neg 13) (neg 3) = (.fundedNegative, (natural 5, natural 2), 8) ∧
    shown (neg 12) (natural 3) = (.fundedNegative, (neg 4, natural 0), 7) ∧
    shown (natural 2) (neg 9) = (.short, (natural 0, natural 2), 6) ∧
    shown (neg 2) (natural 9) = (.shortNegative, (neg 1, natural 7), 7) ∧
    divRow (neg 7) (natural 0) = .undefined := by decide

end LoomE3.Integers
