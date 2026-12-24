import LoomE3.Integers.Division
/-
Division by zero: what each answer asks a proof to carry.

The three answers: (a) the pair (0,x), as E4 has it for naturals; (b) an answer `undefined`, as the
page has it; (c) no value at all. About (c) there is nothing to prove here: a run that gives no value
gives no statement about one, and a proof about a program has to show y ≠ 0 at every division (or
that the run may end there). That is a remark, no theorem.
-/
namespace LoomE3.Integers
open Number

/-- Whatever is answered for y = 0, no pair satisfies what division promises. -/
theorem no_pair_by_zero (x y q r : Number) (hy : y.value = 0) : ¬ IsQuotRem x y q r :=
  fun h => h.divisor_ne_zero hy

/-! ## (a) The pair (0,x) -/

/-- The pair (0,x). -/
def zeroPair (x : Number) : Number × Number := (natural 0, x)

/-- The identity still holds: x = 0·0 + x. -/
theorem zeroPair_identity (x : Number) :
    x.value = (natural 0).value * (zeroPair x).1.value + (zeroPair x).2.value := by
  simp [zeroPair, value_natural]

/-- 0 ≤ r holds exactly if x is no negative. -/
theorem zeroPair_nonneg_iff (x : Number) : 0 ≤ (zeroPair x).2.value ↔ x.isNegative = false := by
  have := isNegative_iff x
  cases h : x.isNegative <;> rw [h] at this <;> simp [zeroPair] at this ⊢ <;> omega

/-- **Counterexample.** −1 by 0 would have the remainder −1: 0 ≤ r fails. -/
theorem zeroPair_nonneg_fails : ¬ ∀ x : Number, 0 ≤ (zeroPair x).2.value :=
  fun h => absurd (h (negative 1 (by decide))) (by decide)

/-- r < |0| fails for every x that is no negative, and holds for a negative, where 0 ≤ r fails. So for
each x just one of the two bounds is broken. -/
theorem zeroPair_below_iff (x : Number) :
    (zeroPair x).2.value < ((natural 0).value.natAbs : Int) ↔ x.isNegative = true := by
  rw [isNegative_iff]; simp [zeroPair, value_natural]

/-- So with answer (a) a proof carries y ≠ 0 for each of the two bounds, and the identity free. -/
def divmodPair (x y : Number) : Number × Number :=
  if y.magnitude = 0 then zeroPair x else quotRem x y

theorem divmodPair_right (x y : Number) :
    x.value = y.value * (divmodPair x y).1.value + (divmodPair x y).2.value ∧
      (y.value ≠ 0 → 0 ≤ (divmodPair x y).2.value ∧
        (divmodPair x y).2.value < (y.value.natAbs : Int)) := by
  unfold divmodPair
  split
  · next h =>
    have e := (magnitude_eq_zero y).1 h
    subst e
    exact ⟨zeroPair_identity x, fun n => absurd rfl n⟩
  · next h =>
    have r := quotRem_right x y (by rw [magnitude_eq] at h; omega)
    exact ⟨r.identity, fun _ => ⟨r.nonneg, r.below⟩⟩

/-! ## (b) The answer `undefined` -/

/-- The answers of `idivmod` on two integers. The wrong kind isn't here: operands are integers.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "The *admitted undefined* is the value undefined.0(⟨⟩)." -/
inductive DivAnswer where
  | pair (q r : Number)
  | undefined
deriving DecidableEq, Repr

/-- `idivmod` on two integers, by its row. -/
def idivmod (x y : Number) : DivAnswer :=
  match divRow x y with
  | .undefined => .undefined
  | row => .pair (rowPair x y row).1 (rowPair x y row).2

theorem idivmod_eq (x y : Number) :
    idivmod x y = if y.magnitude = 0 then .undefined
      else .pair (quotRem x y).1 (quotRem x y).2 := by
  have row : divRow x y = .undefined ↔ y.magnitude = 0 := by
    unfold divRow
    repeat' split
    all_goals simp_all
  unfold idivmod quotRem
  split
  · next h => rw [ite_eq_left (row.1 h)]
  · next h => rw [ite_eq_right (fun e => h (row.2 e))]

/-- **Without a hypothesis on y** the theorem is a distinction of two cases. -/
theorem idivmod_right (x y : Number) :
    match idivmod x y with
    | .pair q r => y.value ≠ 0 ∧ IsQuotRem x y q r
    | .undefined => y.value = 0 := by
  rw [idivmod_eq, magnitude_eq]
  split
  · next q r h =>
    split at h
    · cases h
    · next hy =>
      cases h
      have hy : y.value ≠ 0 := by omega
      exact ⟨hy, quotRem_right x y hy⟩
  · next h =>
    split at h
    · omega
    · cases h

/-- `undefined` comes exactly for y = 0. -/
theorem idivmod_undefined_iff (x y : Number) : idivmod x y = .undefined ↔ y.value = 0 := by
  rw [idivmod_eq, magnitude_eq]
  split
  · simp; omega
  · simp; omega

/-- A pair comes exactly if it is the right one. -/
theorem idivmod_pair_iff (x y q r : Number) : idivmod x y = .pair q r ↔ IsQuotRem x y q r := by
  constructor
  · intro h
    have := idivmod_right x y
    rw [h] at this
    exact this.2
  · intro h
    have hy := h.divisor_ne_zero
    rw [idivmod_eq, (isQuotRem_iff x y q r hy).1 h]
    have : ¬ y.magnitude = 0 := by rw [magnitude_eq]; omega
    simp [this]

end LoomE3.Integers
