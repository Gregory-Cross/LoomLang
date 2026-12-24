import LoomE3.Width
/-
Integers of the trial profile `trial-integers`: the form of a number, its value, its width.

Convention, as in the other files. A sentence after `SOURCE` is copied from the page it names. The
definitions that follow it are PROPOSED readings of that sentence; what Lean proves about them is
proved, and what they say about the page is INFERENCE.
-/
namespace LoomE3.Integers

/-- A number.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "There are two rows of numbers: the naturals, and the negatives."
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "Its digits are those of its magnitude, which is at least 1." -/
inductive Number where
  | natural (n : Nat)
  | negative (magnitude : Nat) (pos : 1 ≤ magnitude)
deriving DecidableEq, Repr

namespace Number

/-- The integer a number stands for. -/
def value : Number → Int
  | natural n => (n : Int)
  | negative m _ => -(m : Int)

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "The *magnitude* |z| of an integer is the natural without its sign." -/
def magnitude : Number → Nat
  | natural n => n
  | negative m _ => m

/-- The kind in the header: is it a negative? -/
def isNegative : Number → Bool
  | natural _ => false
  | negative _ _ => true

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "The *width* of an integer is the width of its magnitude: bits(z) = bits(|z|)." -/
def width (x : Number) : Nat := bits x.magnitude

/-- The number with this sign and this magnitude; the magnitude 0 gives the natural 0.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "but a product 0 is the natural 0, which the size pass shows." -/
def signed (neg : Bool) (m : Nat) : Number :=
  if h : neg = true ∧ 1 ≤ m then negative m h.2 else natural m

theorem value_natural (n : Nat) : (natural n).value = (n : Int) := rfl
theorem value_negative (m : Nat) (pos : 1 ≤ m) : (negative m pos).value = -(m : Int) := rfl

/-- The magnitude is the absolute value. -/
theorem magnitude_eq (x : Number) : x.magnitude = x.value.natAbs := by
  cases x <;> simp only [magnitude, value] <;> omega

/-- The kind says whether the value lies below 0. -/
theorem isNegative_iff (x : Number) : x.isNegative = true ↔ x.value < 0 := by
  cases x <;> simp only [isNegative, value] <;> constructor <;> intro h <;>
    first | omega | trivial | exact absurd h (by decide)

/-- **One number for one integer.** Two numbers with one value are the same number. -/
theorem value_injective {x y : Number} (h : x.value = y.value) : x = y := by
  cases x <;> cases y <;> simp only [value] at h <;> first
    | (congr 1; omega)
    | (exfalso; omega)

/-- **Every integer has a number.** -/
theorem value_surjective (z : Int) : ∃ x : Number, x.value = z := by
  by_cases h : 0 ≤ z
  · exact ⟨natural z.toNat, by simp only [value]; omega⟩
  · exact ⟨negative z.natAbs (by omega), by simp only [value]; omega⟩

/-- **One zero.** The only number with value 0 is the natural 0. -/
theorem one_zero (x : Number) : x.value = 0 ↔ x = natural 0 :=
  ⟨fun h => value_injective h, fun h => by subst h; rfl⟩

/-- **No −0.** No negative has the magnitude 0, or the value 0. -/
theorem no_negative_zero (m : Nat) (pos : 1 ≤ m) :
    (negative m pos).magnitude ≠ 0 ∧ (negative m pos).value ≠ 0 := by
  simp only [magnitude, value]; omega

/-- The magnitude is 0 only for the natural 0. So the zero mark of a header, magnitude 0 at width 1,
decides whether the number is 0. -/
theorem magnitude_eq_zero (x : Number) : x.magnitude = 0 ↔ x = natural 0 := by
  rw [magnitude_eq, ← one_zero]; omega

/-- A sign put on the magnitude 0 gives the natural 0, whatever the sign. -/
theorem signed_zero (neg : Bool) : signed neg 0 = natural 0 := by
  cases neg <;> rfl

theorem value_signed (neg : Bool) (m : Nat) :
    (signed neg m).value = if neg then -(m : Int) else (m : Int) := by
  unfold signed
  cases neg <;> by_cases h : 1 ≤ m <;> simp [h, value]
  omega

theorem magnitude_signed (neg : Bool) (m : Nat) : (signed neg m).magnitude = m := by
  unfold signed
  split <;> rfl

theorem width_signed (neg : Bool) (m : Nat) : (signed neg m).width = bits m := by
  rw [width, magnitude_signed]

/-- A number is its sign and its magnitude. -/
theorem signed_self (x : Number) : signed x.isNegative x.magnitude = x := by
  cases x with
  | natural n => rfl
  | negative m pos => simp [signed, isNegative, magnitude, pos]

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "So −4 has width 3, like 4." -/
example : (negative 4 (by decide)).width = 3 ∧ (natural 4).width = 3 := by decide

end Number
end LoomE3.Integers
