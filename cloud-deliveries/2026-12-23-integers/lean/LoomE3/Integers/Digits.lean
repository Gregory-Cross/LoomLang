import LoomE3.Width
/-
Numbers as lists of binary digits, and the sweeps of a division over such lists.

A list has the digit of place 0 first. A sweep *up* is a recursion that hands its state on to the
rest of the list; a sweep *down* computes on the rest first and then looks at the head, so it sees
the highest place first.
-/
namespace LoomE3.Integers

/-- The number with these digits, place 0 first. -/
def val : List Bool → Nat
  | [] => 0
  | x :: xs => x.toNat + 2 * val xs

/-- The digits of n at places 0 to k−1. -/
def digitsOf : Nat → Nat → List Bool
  | 0, _ => []
  | k + 1, n => (n % 2 == 1) :: digitsOf k (n / 2)

theorem toNat_lt_two (x : Bool) : x.toNat < 2 := by cases x <;> decide

theorem length_digitsOf (k n : Nat) : (digitsOf k n).length = k := by
  induction k generalizing n with
  | zero => rfl
  | succ k ih => simp [digitsOf, ih]

/-- The entry at place i is digit i of n. -/
theorem getElem_digitsOf (k n i : Nat) :
    (digitsOf k n)[i]? = if i < k then some (n.testBit i) else none := by
  induction k generalizing n i with
  | zero => simp [digitsOf]
  | succ k ih =>
    cases i with
    | zero => simp [digitsOf, Nat.testBit_zero, Bool.beq_eq_decide_eq]
    | succ i => simp [digitsOf, ih, Nat.testBit_succ]

theorem val_digitsOf (k n : Nat) : val (digitsOf k n) = n % 2 ^ k := by
  induction k generalizing n with
  | zero => simp [digitsOf, val, Nat.mod_one]
  | succ k ih =>
    have h : (n % 2 == 1).toNat = n % 2 := by
      rcases Nat.mod_two_eq_zero_or_one n with e | e <;> rw [e] <;> rfl
    rw [digitsOf, val, ih, h, Nat.pow_succ, Nat.mul_comm (2 ^ k) 2, Nat.mod_mul]

theorem val_digitsOf_of_lt {k n : Nat} (h : n < 2 ^ k) : val (digitsOf k n) = n := by
  rw [val_digitsOf, Nat.mod_eq_of_lt h]

theorem val_lt (l : List Bool) : val l < 2 ^ l.length := by
  induction l with
  | nil => decide
  | cons x xs ih =>
    have := toNat_lt_two x
    rw [val, List.length_cons, Nat.pow_succ]; omega

theorem val_append (l m : List Bool) : val (l ++ m) = val l + 2 ^ l.length * val m := by
  induction l with
  | nil => simp [val]
  | cons x xs ih =>
    rw [List.cons_append, val, val, ih, List.length_cons, Nat.pow_succ, Nat.mul_comm (2 ^ _) 2,
      Nat.mul_assoc]; omega

theorem val_replicate_false (k : Nat) : val (List.replicate k false) = 0 := by
  induction k with
  | zero => rfl
  | succ k ih => rw [List.replicate_succ, val, ih]; rfl

theorem digitsOf_val (l : List Bool) : digitsOf l.length (val l) = l := by
  induction l with
  | nil => rfl
  | cons x xs ih =>
    have h1 : (x.toNat + 2 * val xs) % 2 = x.toNat := by have := toNat_lt_two x; omega
    have h2 : (x.toNat + 2 * val xs) / 2 = val xs := by have := toNat_lt_two x; omega
    rw [List.length_cons, val, digitsOf, h1, h2, ih]
    cases x <;> rfl

theorem take_digitsOf (j k n : Nat) (h : j ≤ k) : (digitsOf k n).take j = digitsOf j n := by
  induction k generalizing j n with
  | zero => have : j = 0 := by omega
            subst this; rfl
  | succ k ih =>
    cases j with
    | zero => rfl
    | succ j => rw [digitsOf, List.take_succ_cons, ih _ _ (by omega)]; rfl

theorem drop_digitsOf (j k n : Nat) : (digitsOf (j + k) n).drop j = digitsOf k (n / 2 ^ j) := by
  induction j generalizing n with
  | zero => simp
  | succ j ih =>
    rw [Nat.add_right_comm, digitsOf, List.drop_succ_cons, ih, Nat.div_div_eq_div_mul,
      Nat.pow_succ, Nat.mul_comm 2]

theorem val_take (n : Nat) (l : List Bool) : val (l.take n) = val l % 2 ^ n := by
  by_cases h : n ≤ l.length
  · have e := val_digitsOf n (val l)
    rw [← take_digitsOf n l.length _ h, digitsOf_val] at e
    exact e
  · rw [List.take_of_length_le (by omega), Nat.mod_eq_of_lt]
    exact Nat.lt_of_lt_of_le (val_lt l) (Nat.pow_le_pow_right (by decide) (by omega))

/-- Digits cut to the noted width of their value are the digits of that value. -/
theorem take_eq_digitsOf {l : List Bool} {w : Nat} (h : w = bits (val l)) (hw : w ≤ l.length) :
    l.take w = digitsOf (bits (val l)) (val l) := by
  rw [← h, ← take_digitsOf w l.length _ hw, digitsOf_val]

/-! ## Compare, down -/

/-- The relation of the first place, from the top, at which the two differ. -/
def compareDown : List Bool → List Bool → Ordering
  | x :: xs, y :: ys =>
    match compareDown xs ys with
    | .eq => compare x.toNat y.toNat
    | r => r
  | _, _ => .eq

theorem compareDown_eq (xs ys : List Bool) (h : xs.length = ys.length) :
    compareDown xs ys = compare (val xs) (val ys) := by
  induction xs generalizing ys with
  | nil => cases ys with
    | nil => rfl
    | cons y ys => simp at h
  | cons x xs ih =>
    cases ys with
    | nil => simp at h
    | cons y ys =>
      have hx := toNat_lt_two x
      have hy := toNat_lt_two y
      have ih := ih ys (by simpa using h)
      rw [compareDown, ih, val, val]
      rcases Nat.lt_trichotomy (val xs) (val ys) with l | e | g
      · rw [Nat.compare_eq_lt.2 l]; exact (Nat.compare_eq_lt.2 (by omega)).symm
      · rw [e, Nat.compare_eq_eq.2 rfl]
        rcases Nat.lt_trichotomy x.toNat y.toNat with l' | e' | g'
        · rw [Nat.compare_eq_lt.2 l', Nat.compare_eq_lt.2 (by omega)]
        · rw [e', Nat.compare_eq_eq.2 rfl, Nat.compare_eq_eq.2 rfl]
        · rw [Nat.compare_eq_gt.2 g', Nat.compare_eq_gt.2 (by omega)]
      · rw [Nat.compare_eq_gt.2 g]; exact (Nat.compare_eq_gt.2 (by omega)).symm

/-! ## Subtract, up, with borrow -/

/-- The digit x − y − c without its borrow. -/
def subDigit (x y c : Bool) : Bool := (x != y) != c

/-- Does x − y − c need a borrow from the next place? -/
def subBorrow (x y c : Bool) : Bool := (!x && (y || c)) || (y && c)

theorem sub_place (x y c : Bool) :
    (subDigit x y c).toNat + y.toNat + c.toNat = x.toNat + 2 * (subBorrow x y c).toNat := by
  cases x <;> cases y <;> cases c <;> rfl

/-- The digits of xs − ys − c and the borrow that is left after the last place. -/
def subtractUp : List Bool → List Bool → Bool → List Bool × Bool
  | x :: xs, y :: ys, c =>
    let rest := subtractUp xs ys (subBorrow x y c)
    (subDigit x y c :: rest.1, rest.2)
  | _, _, c => ([], c)

theorem length_subtractUp (xs ys : List Bool) (c : Bool) (h : xs.length = ys.length) :
    (subtractUp xs ys c).1.length = xs.length := by
  induction xs generalizing ys c with
  | nil => cases ys <;> rfl
  | cons x xs ih => cases ys with
    | nil => simp at h
    | cons y ys => simp [subtractUp, ih ys _ (by simpa using h)]

theorem subtractUp_val (xs ys : List Bool) (c : Bool) (h : xs.length = ys.length) :
    val (subtractUp xs ys c).1 + val ys + c.toNat
      = val xs + 2 ^ xs.length * (subtractUp xs ys c).2.toNat := by
  induction xs generalizing ys c with
  | nil => cases ys with
    | nil => simp [subtractUp, val]
    | cons y ys => simp at h
  | cons x xs ih =>
    cases ys with
    | nil => simp at h
    | cons y ys =>
      have ih := ih ys (subBorrow x y c) (by simpa using h)
      have p := sub_place x y c
      simp only [subtractUp, val, List.length_cons, Nat.pow_succ]
      rw [Nat.mul_comm (2 ^ _) 2, Nat.mul_assoc]
      omega

/-- No borrow is left exactly if the difference isn't below 0, and then the digits are its digits. -/
theorem subtractUp_right (xs ys : List Bool) (h : xs.length = ys.length) :
    ((subtractUp xs ys false).2 = false ↔ val ys ≤ val xs) ∧
      (val ys ≤ val xs → val (subtractUp xs ys false).1 = val xs - val ys) := by
  have e := subtractUp_val xs ys false h
  have l := val_lt (subtractUp xs ys false).1
  have ly := val_lt ys
  rw [length_subtractUp _ _ _ h] at l
  cases hb : (subtractUp xs ys false).2 <;> rw [hb] at e <;>
    simp only [Bool.toNat_false, Bool.toNat_true, Nat.mul_zero, Nat.mul_one] at e
  · exact ⟨by simp; omega, by omega⟩
  · exact ⟨by simp; omega, by omega⟩

/-! ## Widths noted by a sweep -/

/-- Down: note place+1 at the first digit 1, or at place 0. The list starts at place i; 0 is "none
noted yet". -/
def noteDown (i : Nat) : List Bool → Nat
  | [] => 0
  | x :: xs =>
    let w := noteDown (i + 1) xs
    if w = 0 ∧ (x = true ∨ i = 0) then i + 1 else w

/-- Up: note place+1 at every digit 1, so the highest stays. The list starts at place i, w is what
is noted so far. -/
def noteUp (i w : Nat) : List Bool → Nat
  | [] => w
  | x :: xs => noteUp (i + 1) (if x then i + 1 else w) xs

theorem bits_cons (x : Bool) (n : Nat) (h : n ≠ 0) : bits (x.toNat + 2 * n) = bits n + 1 := by
  rw [Nat.add_comm]; exact bits_double (by omega) (toNat_lt_two x)

theorem noteDown_spec (i : Nat) (l : List Bool) :
    noteDown i l = if val l = 0 then (if i = 0 ∧ l ≠ [] then 1 else 0) else i + bits (val l) := by
  induction l generalizing i with
  | nil => simp [noteDown, val]
  | cons x xs ih =>
    rw [noteDown, ih, val]
    by_cases h : val xs = 0
    · cases x <;> by_cases i0 : i = 0 <;> simp [h, i0, bits]
      all_goals decide
    · have b := bits_cons x _ h
      have h' : ¬ x.toNat + 2 * val xs = 0 := by omega
      simp only [h, h', ite_false, b]
      split <;> omega

/-- The sweep down over all places of a number notes its width. -/
theorem noteDown_right {l : List Bool} (h : l ≠ []) : noteDown 0 l = bits (val l) := by
  rw [noteDown_spec]
  by_cases h0 : val l = 0
  · simp [h0, h, bits]
  · simp [h0]

theorem noteUp_spec (i w : Nat) (l : List Bool) :
    noteUp i w l = if val l = 0 then w else i + bits (val l) := by
  induction l generalizing i w with
  | nil => simp [noteUp, val]
  | cons x xs ih =>
    rw [noteUp, ih, val]
    by_cases h : val xs = 0
    · cases x <;> simp [h, bits]
      all_goals decide
    · have b := bits_cons x _ h
      have h' : ¬ x.toNat + 2 * val xs = 0 := by omega
      simp only [h, h', ite_false, b]; omega

/-! ## Adding 1 at the lowest place with digit 0 -/

/-- The lowest place with digit 0, or the length if there is none. -/
def lowestZero : List Bool → Nat
  | [] => 0
  | false :: _ => 0
  | true :: xs => lowestZero xs + 1

theorem lowestZero_le (l : List Bool) : lowestZero l ≤ l.length := by
  induction l with
  | nil => exact Nat.le_refl _
  | cons x xs ih => cases x <;> simp [lowestZero, ih]

/-- The page's digits of Q+1: 0 below t, 1 at t, those of Q above. If t is the length K of the
list, this has one digit more, at place K. -/
def plusOne (t : Nat) (l : List Bool) : List Bool :=
  List.replicate t false ++ true :: l.drop (t + 1)

/-- The same, place by place. -/
theorem getElem_plusOne (t i : Nat) (l : List Bool) :
    (plusOne t l)[i]? = if i < t then some false else if i = t then some true else l[i]? := by
  unfold plusOne
  by_cases h : i < t
  · rw [List.getElem?_append_left (by simpa using h)]; simp [h]
  · rw [List.getElem?_append_right (by simp; omega), List.length_replicate]
    by_cases e : i = t
    · subst e; simp
    · obtain ⟨j, rfl⟩ : ∃ j, i = t + 1 + j := ⟨i - (t + 1), by omega⟩
      rw [show t + 1 + j - t = j + 1 by omega, List.getElem?_cons_succ, List.getElem?_drop]
      simp [h, e]

theorem length_plusOne (l : List Bool) (t : Nat) (h : t ≤ l.length) :
    (plusOne t l).length = if t = l.length then l.length + 1 else l.length := by
  simp only [plusOne, List.length_append, List.length_replicate, List.length_cons,
    List.length_drop]
  split <;> omega

/-- **The correction is right.** With t the lowest place with digit 0, the digits are those of
Q+1. -/
theorem val_plusOne (l : List Bool) : val (plusOne (lowestZero l) l) = val l + 1 := by
  induction l with
  | nil => rfl
  | cons x xs ih =>
    cases x with
    | false => simp [lowestZero, plusOne, val]; omega
    | true =>
      have : plusOne (lowestZero (true :: xs)) (true :: xs)
          = false :: plusOne (lowestZero xs) xs := by
        simp [lowestZero, plusOne, List.replicate_succ]
      rw [this, val, ih, val]; simp; omega

theorem two_pow_lowestZero_le (l : List Bool) : 2 ^ lowestZero l ≤ val l + 1 := by
  induction l with
  | nil => decide
  | cons x xs ih =>
    cases x with
    | false => simp [lowestZero, val]
    | true => rw [lowestZero, Nat.pow_succ, val]; simp; omega

/-- The width of Q+1 from what is noted: the width of Q, and t+1. -/
theorem bits_succ_noted (l : List Bool) :
    bits (val l + 1) = max (bits (val l)) (lowestZero l + 1) := by
  apply Nat.le_antisymm
  · by_cases h : val l + 1 < 2 ^ bits (val l)
    · have := (lt_two_pow_iff_bits_le (bits_pos _)).1 h; omega
    · -- then val l + 1 is the power of two itself, and so is what stands above place t
      have lt := lt_two_pow_bits (val l)
      have e : val l + 1 = 2 ^ bits (val l) := by omega
      have : bits (val l) ≤ lowestZero l := by
        generalize bits (val l) = w at e
        clear h lt
        induction l generalizing w with
        | nil =>
          cases w with
          | zero => simp
          | succ w => rw [val, Nat.pow_succ] at e; omega
        | cons x xs ih =>
          cases w with
          | zero => omega
          | succ w =>
            rw [Nat.pow_succ, val] at e
            cases x with
            | false => simp at e; omega
            | true => simp at e; have := ih w (by omega); rw [lowestZero]; omega
      rw [e, bits_two_pow]; omega
  · have h1 := bits_mono (Nat.le_succ (val l))
    have h2 := lt_bits_of_two_pow_le (two_pow_lowestZero_le l)
    simp only [Nat.succ_eq_add_one] at h1; omega

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "Its width is that of Q, or one more if all digits of Q are 1." -/
theorem bits_succ (Q : Nat) :
    bits (Q + 1) = if Q + 1 = 2 ^ bits Q then bits Q + 1 else bits Q := by
  have lt := lt_two_pow_bits Q
  split
  · next h => rw [h, bits_two_pow]
  · next h =>
    have h1 := bits_mono (Nat.le_succ Q)
    have h2 := (lt_two_pow_iff_bits_le (n := Q + 1) (bits_pos Q)).1 (by omega)
    simp only [Nat.succ_eq_add_one] at h1; omega

end LoomE3.Integers
