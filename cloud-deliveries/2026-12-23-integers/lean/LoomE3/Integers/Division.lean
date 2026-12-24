import LoomE3.Integers.Number
/-
Division as section I-d of the page does it: by rows, from the quotient Q and the rest s of the
magnitudes. Here Q and s are Lean's `/` and `%` on naturals; `Schedule.lean` finds them digit by
digit.
-/
namespace LoomE3.Integers
open Number

/-- The rows of `idivmod` on two integers. -/
inductive DivRow where
  | undefined | short | shortNegative | funded | fundedNegative
deriving DecidableEq, Repr

/-- The row, from the headers alone: the kinds, the widths and the zero mark of y.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "The zero mark serves only to know y = 0 for `idivmod`." -/
def divRow (x y : Number) : DivRow :=
  if y.magnitude = 0 then .undefined
  else if x.width < y.width then
    if x.isNegative then .shortNegative else .short
  else if x.isNegative then .fundedNegative else .funded

/-- The pair (q,r) of a row. The row `undefined` has none; the pair written there is never used by
`idivmod` (`ByZero.lean`), it only makes the function total.

short: SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "q = 0 and r = x, as in DIVISION: a+1+3 cells, one step each."
short-negative: SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "Here 0 < |x| < |y|, so x = −|y| + (|y|−|x|): q is −1 or 1 and r = |y|−|x|."
funded: SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "q is negative if y is and q ≠ 0."
funded-negative: SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "If s = 0, then |q| = Q and r = 0. Else x = −|y|(Q+1) + (|y|−s), so |q| = Q+1 and r = |y|−s." -/
def rowPair (x y : Number) : DivRow → Number × Number
  | .undefined => (natural 0, natural 0)
  | .short => (natural 0, natural x.magnitude)
  | .shortNegative => (signed (!y.isNegative) 1, natural (y.magnitude - x.magnitude))
  | .funded =>
    (signed y.isNegative (x.magnitude / y.magnitude), natural (x.magnitude % y.magnitude))
  | .fundedNegative =>
    if x.magnitude % y.magnitude = 0 then
      (signed (!y.isNegative) (x.magnitude / y.magnitude), natural 0)
    else
      (signed (!y.isNegative) (x.magnitude / y.magnitude + 1),
        natural (y.magnitude - x.magnitude % y.magnitude))

/-- Quotient and remainder of x by y, for y ≠ 0. -/
def quotRem (x y : Number) : Number × Number := rowPair x y (divRow x y)

/-- What the pair must satisfy.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "the tuple ⟨q,r⟩ with x = yq + r and 0 ≤ r < \|y\|" -/
structure IsQuotRem (x y q r : Number) : Prop where
  identity : x.value = y.value * q.value + r.value
  nonneg : 0 ≤ r.value
  below : r.value < (y.value.natAbs : Int)

/-- A remainder that isn't below 0 is a natural. -/
theorem IsQuotRem.natural_rem {x y q r : Number} (h : IsQuotRem x y q r) :
    r = natural r.magnitude := by
  cases r with
  | natural n => rfl
  | negative m pos => have := h.nonneg; simp only [value] at this; omega

/-! The four rows, each by itself. `X` and `Y` are the magnitudes. -/

/-- A natural is its magnitude, a negative the opposite of it. -/
theorem value_eq (x : Number) :
    x.value = if x.isNegative then -(x.magnitude : Int) else (x.magnitude : Int) := by
  cases x <;> rfl

/-- `y · (± Q) = ± |y| Q`, with the sign of the result chosen by `flip`. -/
theorem mul_signed (y : Number) (flip : Bool) (Q : Nat) :
    y.value * (signed (flip != y.isNegative) Q).value
      = if flip then -((y.magnitude * Q : Nat) : Int) else ((y.magnitude * Q : Nat) : Int) := by
  rw [value_signed, value_eq y]
  cases y.isNegative <;> cases flip <;> simp [Int.neg_mul, Int.mul_neg]

theorem short_right {x y : Number} (hx : x.isNegative = false) (h : x.width < y.width) :
    IsQuotRem x y (rowPair x y .short).1 (rowPair x y .short).2 := by
  have lt : x.magnitude < y.magnitude := compare_width h
  have xv := value_eq x
  simp only [hx, Bool.false_eq_true, ite_false] at xv
  simp only [rowPair]
  constructor
  · rw [xv, value_natural, value_natural]; omega
  · rw [value_natural]; omega
  · rw [value_natural, ← magnitude_eq]; omega

theorem shortNegative_right {x y : Number} (hx : x.isNegative = true) (h : x.width < y.width) :
    IsQuotRem x y (rowPair x y .shortNegative).1 (rowPair x y .shortNegative).2 := by
  have lt : x.magnitude < y.magnitude := compare_width h
  have xpos : x.magnitude ≠ 0 := by
    intro e; rw [(magnitude_eq_zero x).1 e] at hx; exact absurd hx (by decide)
  have xv := value_eq x
  have m := mul_signed y true 1
  simp only [hx, ite_true] at xv
  simp only [Bool.true_bne, ite_true] at m
  simp only [rowPair]
  constructor
  · rw [m, xv, value_natural]; omega
  · rw [value_natural]; omega
  · rw [value_natural, ← magnitude_eq]; omega

theorem funded_right {x y : Number} (hx : x.isNegative = false) (hy : y.magnitude ≠ 0) :
    IsQuotRem x y (rowPair x y .funded).1 (rowPair x y .funded).2 := by
  have e := Nat.div_add_mod x.magnitude y.magnitude
  have l := Nat.mod_lt x.magnitude (Nat.pos_of_ne_zero hy)
  have m := mul_signed y false (x.magnitude / y.magnitude)
  have xv := value_eq x
  simp only [hx, Bool.false_bne, Bool.false_eq_true, ite_false] at m xv
  simp only [rowPair]
  constructor
  · rw [m, xv, value_natural]; omega
  · rw [value_natural]; omega
  · rw [value_natural, ← magnitude_eq]; omega

theorem fundedNegative_right {x y : Number} (hx : x.isNegative = true) (hy : y.magnitude ≠ 0) :
    IsQuotRem x y (rowPair x y .fundedNegative).1 (rowPair x y .fundedNegative).2 := by
  have e := Nat.div_add_mod x.magnitude y.magnitude
  have l := Nat.mod_lt x.magnitude (Nat.pos_of_ne_zero hy)
  have xv := value_eq x
  simp only [hx, ite_true] at xv
  simp only [rowPair]
  split
  · next s =>
    have m := mul_signed y true (x.magnitude / y.magnitude)
    simp only [Bool.true_bne, ite_true] at m
    constructor
    · rw [m, xv, value_natural]; omega
    · rw [value_natural]; omega
    · rw [value_natural, ← magnitude_eq]; omega
  · next s =>
    have m := mul_signed y true (x.magnitude / y.magnitude + 1)
    simp only [Bool.true_bne, ite_true, Nat.mul_succ] at m
    constructor
    · rw [m, xv, value_natural]; omega
    · rw [value_natural]; omega
    · rw [value_natural, ← magnitude_eq]; omega

/-- **Main theorem.** For all x and all y ≠ 0 the pair (q,r) of the page satisfies x = yq + r and
0 ≤ r < |y|. -/
theorem quotRem_right (x y : Number) (hy : y.value ≠ 0) :
    IsQuotRem x y (quotRem x y).1 (quotRem x y).2 := by
  have hy' : y.magnitude ≠ 0 := by rw [magnitude_eq]; omega
  unfold quotRem divRow
  simp only [hy', ite_false]
  split
  · next h =>
    cases hx : x.isNegative
    · exact short_right hx h
    · exact shortNegative_right hx h
  · cases hx : x.isNegative
    · exact funded_right hx hy'
    · exact fundedNegative_right hx hy'

/-- The remainder is a natural: its kind says so. -/
theorem rem_natural (x y : Number) (hy : y.value ≠ 0) :
    (quotRem x y).2 = natural (quotRem x y).2.magnitude :=
  (quotRem_right x y hy).natural_rem

/-! The four combinations of signs. -/

theorem quotRem_natural_natural (n d : Nat) (hd : 1 ≤ d) :
    IsQuotRem (natural n) (natural d) (quotRem (natural n) (natural d)).1
      (quotRem (natural n) (natural d)).2 :=
  quotRem_right _ _ (by simp only [value]; omega)

theorem quotRem_natural_negative (n d : Nat) (hd : 1 ≤ d) :
    IsQuotRem (natural n) (negative d hd) (quotRem (natural n) (negative d hd)).1
      (quotRem (natural n) (negative d hd)).2 :=
  quotRem_right _ _ (by simp only [value]; omega)

theorem quotRem_negative_natural (n d : Nat) (hn : 1 ≤ n) (hd : 1 ≤ d) :
    IsQuotRem (negative n hn) (natural d) (quotRem (negative n hn) (natural d)).1
      (quotRem (negative n hn) (natural d)).2 :=
  quotRem_right _ _ (by simp only [value]; omega)

theorem quotRem_negative_negative (n d : Nat) (hn : 1 ≤ n) (hd : 1 ≤ d) :
    IsQuotRem (negative n hn) (negative d hd) (quotRem (negative n hn) (negative d hd)).1
      (quotRem (negative n hn) (negative d hd)).2 :=
  quotRem_right _ _ (by simp only [value]; omega)

/-- Such a pair exists only for y ≠ 0, since 0 ≤ r < |0| can't hold. -/
theorem IsQuotRem.divisor_ne_zero {x y q r : Number} (h : IsQuotRem x y q r) : y.value ≠ 0 := by
  have := h.nonneg
  have := h.below
  omega

/-- **Agreement with Lean.** Any such pair is Lean's `Int.ediv` and `Int.emod`. -/
theorem IsQuotRem.eq_ediv_emod {x y q r : Number} (h : IsQuotRem x y q r) :
    q.value = x.value / y.value ∧ r.value = x.value % y.value := by
  have e := h.identity
  have lo := h.nonneg
  have hi := h.below
  have both : x.value / y.value = q.value ∧ x.value % y.value = r.value := by
    by_cases s : 0 < y.value
    · exact (Int.ediv_emod_unique s).2 ⟨by omega, lo, by omega⟩
    · exact (Int.ediv_emod_unique' (by omega)).2 ⟨by omega, lo, by omega⟩
  exact ⟨both.1.symm, both.2.symm⟩

/-- **Uniqueness.** There is only one such pair. -/
theorem IsQuotRem.unique {x y q r q' r' : Number}
    (h : IsQuotRem x y q r) (h' : IsQuotRem x y q' r') : q = q' ∧ r = r' := by
  have a := h.eq_ediv_emod
  have b := h'.eq_ediv_emod
  exact ⟨value_injective (a.1.trans b.1.symm), value_injective (a.2.trans b.2.symm)⟩

/-- The page's pair has the values of `x / y` and `x % y` on `Int`. -/
theorem quotRem_eq_ediv_emod (x y : Number) (hy : y.value ≠ 0) :
    (quotRem x y).1.value = x.value / y.value ∧ (quotRem x y).2.value = x.value % y.value :=
  (quotRem_right x y hy).eq_ediv_emod

/-- The spec and the function say the same. -/
theorem isQuotRem_iff (x y q r : Number) (hy : y.value ≠ 0) :
    IsQuotRem x y q r ↔ quotRem x y = (q, r) := by
  constructor
  · intro h
    have u := (quotRem_right x y hy).unique h
    exact Prod.ext u.1 u.2
  · intro h
    have := quotRem_right x y hy
    rwa [h] at this

/-- The rows agree with E4's division where both apply: on naturals with a divisor above 0. -/
theorem quotRem_naturals (n d : Nat) (hd : 1 ≤ d) :
    quotRem (natural n) (natural d) = (natural (n / d), natural (n % d)) := by
  apply (isQuotRem_iff _ _ _ _ (by rw [value_natural]; omega)).1
  have e := Nat.div_add_mod n d
  have l := Nat.mod_lt n hd
  constructor
  · simp only [value_natural]; rw [← Int.natCast_mul]; omega
  · rw [value_natural]; omega
  · simp only [value_natural]; omega

/-! The faults this division guards against, as proved counterexamples. -/

/-- Without the step from Q to Q+1 the pair is wrong: −7 by 2 would give −3 and 1. -/
theorem no_correction_wrong : ¬ IsQuotRem (negative 7 (by decide)) (natural 2)
    (signed true (7 / 2)) (natural (2 - 7 % 2)) :=
  fun h => absurd h.identity (by decide)

/-- Cutting off at 0 (−7 by 2 as −3 and −1) keeps the identity and breaks 0 ≤ r. -/
theorem truncation_wrong : ¬ IsQuotRem (negative 7 (by decide)) (natural 2)
    (negative 3 (by decide)) (negative 1 (by decide)) :=
  fun h => absurd h.nonneg (by decide)

example : quotRem (natural 7) (natural 2) = (natural 3, natural 1) := by decide
example : quotRem (natural 7) (negative 2 (by decide)) = (negative 3 (by decide), natural 1) := by decide
example : quotRem (negative 7 (by decide)) (natural 2) = (negative 4 (by decide), natural 1) := by decide
example : quotRem (negative 7 (by decide)) (negative 2 (by decide)) = (natural 4, natural 1) := by decide
example : quotRem (negative 1 (by decide)) (natural 5) = (negative 1 (by decide), natural 4) := by decide
example : quotRem (negative 6 (by decide)) (natural 2) = (negative 3 (by decide), natural 0) := by decide

end LoomE3.Integers
