import LoomE3.Integers.Schedule
/-
Widths of the results, the numbers of steps, and the size of the fields: sections I-c and I-d.
-/
namespace LoomE3.Integers
open Number

/-! ## Construction c ≤ R of the division rows -/

/-- Column R of the table of I-c, from the widths a and b. -/
def rowR (a b : Nat) : DivRow → Nat
  | .undefined => 0
  | .short => a + 4
  | .shortNegative => b + 4
  | .funded => a + 4
  | .fundedNegative => a + 5

/-- What a division constructs: three cells of the tuple, the digits of q and those of r. -/
def pairCells (p : Number × Number) : Nat := 3 + p.1.width + p.2.width

theorem bits_mod_le (n : Nat) {d : Nat} (hd : 1 ≤ d) : bits (n % d) ≤ bits d :=
  bits_mono (Nat.le_of_lt (Nat.mod_lt n hd))

/-- **c ≤ R in every row that divides.** -/
theorem pairCells_le (x y : Number) (hy : y.value ≠ 0) :
    pairCells (quotRem x y) ≤ rowR x.width y.width (divRow x y) := by
  have hy' : y.magnitude ≠ 0 := by rw [magnitude_eq]; omega
  have hd := Nat.pos_of_ne_zero hy'
  have one : bits 1 = 1 := rfl
  have zero : bits 0 = 1 := rfl
  unfold quotRem divRow
  simp only [hy', ite_false]
  split
  · next h =>
    split
    · simp only [rowPair, pairCells, rowR, width_signed, one]
      have : (natural (y.magnitude - x.magnitude)).width ≤ y.width := bits_mono (Nat.sub_le _ _)
      omega
    · simp only [rowPair, pairCells, rowR]
      have : (natural x.magnitude).width = x.width := rfl
      have : (natural 0).width = 1 := rfl
      omega
  · next h =>
    have h : bits y.magnitude ≤ bits x.magnitude := Nat.le_of_not_lt h
    have q := bits_div_le hd h
    have r := bits_mod_le x.magnitude hd
    have bx : x.width = bits x.magnitude := rfl
    have py := bits_pos y.magnitude
    unfold roundCount at q
    split
    · simp only [rowPair]
      split
      · simp only [pairCells, rowR, width_signed]
        have : (natural 0).width = 1 := rfl
        omega
      · have s := bits_succ (x.magnitude / y.magnitude)
        have r' : bits (y.magnitude - x.magnitude % y.magnitude) ≤ bits y.magnitude :=
          bits_mono (Nat.sub_le _ _)
        simp only [pairCells, rowR, width_signed]
        have : (natural (y.magnitude - x.magnitude % y.magnitude)).width
          = bits (y.magnitude - x.magnitude % y.magnitude) := rfl
        split at s <;> omega
    · simp only [rowPair, pairCells, rowR, width_signed]
      have : (natural (x.magnitude % y.magnitude)).width = bits (x.magnitude % y.magnitude) := rfl
      omega

/-- Row `short`: c = a+4 exactly. -/
theorem short_cells (x y : Number) : pairCells (rowPair x y .short) = x.width + 4 := by
  have : (natural x.magnitude).width = x.width := rfl
  have : (natural 0).width = 1 := rfl
  simp only [rowPair, pairCells]; omega

/-- Row `short-negative`: c = 3 + 1 + bits(r). -/
theorem shortNegative_cells (x y : Number) :
    pairCells (rowPair x y .shortNegative) = 3 + 1 + (rowPair x y .shortNegative).2.width := by
  simp only [rowPair, pairCells, width_signed]; rfl

/-- The bound a+5 is reached, so the row needs one cell more than for x ≥ 0: −28 by 9 is −4, 8. -/
example : pairCells (quotRem (negative 28 (by decide)) (natural 9))
    = (negative 28 (by decide)).width + 5 := by decide

/-! ## Construction c ≤ R of sum, difference, product -/

theorem bits_add_le (X Y : Nat) : bits (X + Y) ≤ max (bits X) (bits Y) + 1 :=
  (add_range X Y).2

/-- The magnitude of a difference has at most m digits, whichever operand is larger. -/
theorem bits_sub_le (X Y : Nat) :
    bits (X - Y) ≤ max (bits X) (bits Y) ∧ bits (Y - X) ≤ max (bits X) (bits Y) :=
  ⟨Nat.le_trans (bits_mono (Nat.sub_le X Y)) (Nat.le_max_left _ _),
    Nat.le_trans (bits_mono (Nat.sub_le Y X)) (Nat.le_max_right _ _)⟩

theorem bits_mul_le (X Y : Nat) : bits (X * Y) ≤ bits X + bits Y := by
  have px := bits_pos X
  apply (lt_two_pow_iff_bits_le (by omega)).1
  rw [Nat.pow_add]
  exact Nat.mul_lt_mul_of_lt_of_le (lt_two_pow_bits X) (Nat.le_of_lt (lt_two_pow_bits Y))
    (Nat.pow_pos (by decide))

/-! ## The number of steps -/

/-- The steps of the schedules, one constructor for each kind, each at its place. `top` is the step
for the digit of Q+1 at place K. -/
inductive Action where
  | load (place : Nat)
  | shift (round place : Nat)
  | compare (round place : Nat)
  | subtract (round place : Nat)
  | quotient (round : Nat)
  | remainder (place : Nat)
  | top (place : Nat)
  | head | slotQ | slotR
deriving DecidableEq, Repr

/-- Places n−1 down to 0. -/
def down (n : Nat) : List Nat := (List.range n).reverse

/-- One round over a buffer of B cells: shift down, compare down, subtract up, the quotient digit. -/
def roundActions (B k : Nat) : List Action :=
  (down B).map (.shift k) ++ (down B).map (.compare k) ++ (List.range B).map (.subtract k)
    ++ [.quotient k]

/-- Load and rounds, for divisor width b and K rounds, with the steps `between` them. -/
def front (b K : Nat) (between : List Action := []) : List Action :=
  (down (b + 1)).map .load ++ between ++ (down K).flatMap (roundActions (b + 1))

/-- One pass for x ≥ 0: the last sweep goes down. -/
def passFunded (b K : Nat) : List Action := front b K ++ (down b).map .remainder

/-- One pass for x < 0: the last sweep goes up. -/
def passNegative (b K : Nat) (between : List Action := []) : List Action :=
  front b K between ++ (List.range b).map .remainder

/-- What the row `funded` reserves: two passes, then the pair. -/
def reservedFunded (b K : Nat) : List Action :=
  passFunded b K ++ passFunded b K ++ [.head, .slotQ, .slotR]

/-- What the row `funded-negative` reserves: the second pass has the step for place K besides.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "The second pass has one more step between load and rounds, for the digit of Q+1 at place K." -/
def reservedNegative (b K : Nat) : List Action :=
  passNegative b K ++ passNegative b K [.top K] ++ [.head, .slotQ, .slotR]

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "For division K = a−b+1 and N = 2B + 2K(3B+1) + 2b + 3, as in DIVISION." -/
def stepsN (b K : Nat) : Nat := 2 * (b + 1) + 2 * K * (3 * (b + 1) + 1) + 2 * b + 3

theorem length_flatMap_const {α β : Type} (f : α → List β) (c : Nat) (l : List α)
    (h : ∀ x, (f x).length = c) : (l.flatMap f).length = l.length * c := by
  induction l with
  | nil => simp
  | cons x xs ih => rw [List.flatMap_cons, List.length_append, h, ih, List.length_cons,
      Nat.succ_mul, Nat.add_comm]

theorem length_down (n : Nat) : (down n).length = n := by simp [down]

theorem length_roundActions (B k : Nat) : (roundActions B k).length = 3 * B + 1 := by
  simp only [roundActions, List.length_append, List.length_map, length_down, List.length_range,
    List.length_singleton]; omega

theorem length_front (b K : Nat) (between : List Action) :
    (front b K between).length = (b + 1) + between.length + K * (3 * (b + 1) + 1) := by
  rw [front, List.length_append, List.length_append, List.length_map, length_down,
    length_flatMap_const _ _ _ (length_roundActions _), length_down]

/-- **Two passes and the pair are N steps.** -/
theorem length_reservedFunded (b K : Nat) : (reservedFunded b K).length = stepsN b K := by
  simp only [reservedFunded, passFunded, List.length_append, List.length_map, length_down,
    length_front, List.length_cons, List.length_nil, stepsN]
  rw [Nat.mul_assoc]; omega

/-- **For x < 0 they are N+1 steps.** -/
theorem length_reservedNegative (b K : Nat) : (reservedNegative b K).length = stepsN b K + 1 := by
  simp only [reservedNegative, passNegative, List.length_append, List.length_map,
    List.length_range, length_front, List.length_cons, List.length_nil, stepsN]
  rw [Nat.mul_assoc]; omega

/-- The same number in the other form of DIVISION-PRICE.md, with B = b+1. -/
theorem stepsN_eq (b K : Nat) : stepsN b K = 6 * K * (b + 1) + 2 * K + 4 * (b + 1) + 1 := by
  unfold stepsN
  have e : 2 * K * (3 * (b + 1) + 1) = 6 * K * (b + 1) + 2 * K := by
    rw [Nat.mul_add (2 * K), Nat.mul_one, ← Nat.mul_assoc (2 * K) 3, Nat.mul_right_comm 2 K 3]
  omega

/-- The step count of `short-negative`: b places twice, the digit of q, three cells of the tuple. -/
theorem shortNegative_steps (b : Nat) :
    ((List.range b).map Action.remainder ++ ((List.range b).map Action.remainder
      ++ [Action.quotient 0] ++ [Action.head, .slotQ, .slotR])).length = 2 * b + 4 := by
  simp only [List.length_append, List.length_map, List.length_range, List.length_cons,
    List.length_nil]; omega

/-- **The fields have room.** With P = 2(a+b+2) and p = bits P, the fields that the row
`funded-negative` adds or enlarges are below 2^p: the place t, the width of |y|−s, the width of
Q+1 and the number of cells formed. Positions and small states are at most 15 < 2^p. -/
theorem fields_fit {n d : Nat} (hd : 1 ≤ d) (h : bits d ≤ bits n) :
    let p := bits (2 * (bits n + bits d + 2))
    (divide n d).lowest < 2 ^ p ∧ bits (d - n % d) < 2 ^ p ∧ bits (n / d + 1) < 2 ^ p ∧
      bits n + 5 < 2 ^ p ∧ 15 < 2 ^ p := by
  have P := lt_two_pow_bits (2 * (bits n + bits d + 2))
  obtain ⟨_, _, len, _, _, t, _⟩ := divide_right hd h
  have tl := lowestZero_le (divide n d).quotient
  rw [← t, len] at tl
  have pn := bits_pos n
  have pd := bits_pos d
  have r : bits (d - n % d) ≤ bits d := bits_mono (Nat.sub_le _ _)
  have q := bits_div_le hd h
  have s := bits_succ (n / d)
  unfold roundCount at tl q
  have four : 2 ^ 4 ≤ 2 ^ bits (2 * (bits n + bits d + 2)) := by
    apply Nat.pow_le_pow_right (by decide)
    exact lt_bits_of_two_pow_le (k := 3) (by omega)
  refine ⟨by omega, by omega, ?_, by omega, by omega⟩
  split at s <;> omega

end LoomE3.Integers
