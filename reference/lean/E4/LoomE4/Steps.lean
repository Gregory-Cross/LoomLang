import LoomE4.Digits
/-
The steps that two prices count. The page gives work as a + b + R + T + γ, and γ is a number of steps. For the division of a shorter
number by a longer one (γ = R) and for `and`, `or`, `xor` (γ = R + 1) this file writes the steps down as lists and proves that they do
the job and that there are exactly γ of them, for all numbers.

A step is what one entry of such a list says, and nothing else: no time, no instruction of a machine. That one entry counts as one step is
the unit of the page, not a theorem. The steps of a funded division are in LongDivision.lean, those of a product in LongProduct.lean. Nothing is said of the steps of a shift, a sum or a comparison.
-/
namespace LoomE4

/-! ### Forming a number digit by digit -/

/-- The number that has the digits of n at the listed places and 0 elsewhere. -/
def fromPlaces (n : Nat) (places : List Nat) : Nat := (places.map fun i => 2 ^ i * (n.testBit i).toNat).sum

theorem fromPlaces_range (n k : Nat) : fromPlaces n (List.range k) = n % 2 ^ k := by
  induction k with
  | zero => simp [fromPlaces, Nat.mod_one]
  | succ k ih =>
    unfold fromPlaces at ih ⊢
    rw [List.range_succ, List.map_append, List.sum_append, ih, Nat.mod_pow_succ]; simp [Nat.toNat_testBit]

/-- The digits at all places below the width of a number give the number. -/
theorem fromPlaces_bits (n : Nat) : fromPlaces n (List.range (bits n)) = n := by
  rw [fromPlaces_range, Nat.mod_eq_of_lt (lt_two_pow_bits n)]

/-! ### The division of a shorter number by a longer one -/

/-- One step of the short division. `remainder i` reads digit i of the dividend and forms digit i of the remainder. The others read nothing:
`quotient` forms the one digit 0 of the quotient, `head` the head of the pair, `slot` one of its two places. -/
inductive ShortStep where
  | remainder (place : Nat) | quotient | head | slot (second : Bool)
deriving DecidableEq, Repr

/-- The list of steps, made from the width a of the dividend alone.
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "*Remainder.* One sweep, places a−1 down to 0 of n, a actions. Each reads the digit and forms that digit's cell of r."
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "*Quotient.* One action: form the one cell of q, the digit 0."
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "*The pair.* Three actions, as at the end of (iv)." -/
def shortSteps (a : Nat) : List ShortStep :=
  (List.range a).reverse.map .remainder ++ [.quotient, .head, .slot false, .slot true]

/-- The places of the remainder that a list of steps forms, in their order. They are also the places of the dividend that it reads. -/
def ShortStep.places (l : List ShortStep) : List Nat := l.filterMap fun | .remainder i => some i | _ => none

theorem short_places (a : Nat) : ShortStep.places (shortSteps a) = (List.range a).reverse := by
  simp only [ShortStep.places, shortSteps, List.filterMap_append, List.filterMap_map]
  have : ((fun | .remainder i => some i | _ => none : ShortStep → Option Nat) ∘ ShortStep.remainder) = some := rfl
  rw [this, List.filterMap_some]; simp

/-- THEOREM (R steps are enough for the short division, and all are used). Let y have more digits than x, and let a be the width of x and
R = a + 4. The list has R steps, and no step stands in it twice. The digits of x that it reads, formed again at their places, are x mod y;
they are the digits that the page's table names, each read once. The quotient x / y is the single digit 0. Each step forms one cell, and
the cells are as many as the construction that is paid. The work is a + b + R + T and these R steps. -/
theorem short_steps_enough {x y : Nat} (h : bits x < bits y) :
    let l := shortSteps (bits x)
    l.length = bits x + 4 ∧ l.Nodup ∧
    fromPlaces x (ShortStep.places l) = x % y ∧ bits (x % y) = (ShortStep.places l).length ∧ x / y = 0 ∧
    (∃ r, digits .divmod x y = ⟨none, some [r]⟩ ∧ r.right = false ∧ ∀ i, i ∈ ShortStep.places l ↔ r.has i) ∧
    (divmodQuote x y).cons = l.length ∧
    (divmodQuote x y).work = bits x + bits y + (bits x + 4) + 8 * pw (bits x) (bits y) + l.length := by
  have px := bits_pos x
  have hy : y ≠ 0 := by rintro rfl; rw [bits_zero] at h; omega
  have d := div_short h
  have len : (shortSteps (bits x)).length = bits x + 4 := by simp [shortSteps]
  refine ⟨len, ?_, ?_, ?_, d.1, ?_, ?_, ?_⟩
  · have : ((List.range (bits x)).reverse.map ShortStep.remainder).Nodup :=
      List.Pairwise.map _ (fun _ _ (h : _ ≠ _) e => h (ShortStep.remainder.inj e))
        (List.pairwise_reverse.2 (List.nodup_range.imp fun h e => h e.symm))
    refine List.nodup_append.2 ⟨this, by decide, ?_⟩
    intro s hs t ht e
    simp only [List.mem_map] at hs
    obtain ⟨i, _, rfl⟩ := hs
    subst e; simp at ht
  · rw [short_places, d.2, fromPlaces, List.map_reverse, List.sum_reverse]; exact fromPlaces_bits x
  · rw [short_places, d.2]; simp
  · refine ⟨⟨false, bits x - 1, 0, .remainder⟩, by simp only [digits, hy, h, ite_true, ite_false], rfl, fun i => ?_⟩
    rw [short_places]; simp only [List.mem_reverse, List.mem_range, Range.has]; omega
  · rw [len]; simp only [divmodQuote, hy, h, ite_true, ite_false, Quote.known]
  · rw [len]; simp only [divmodQuote, hy, h, ite_true, ite_false, Quote.known]

/-! ### `and`, `or`, `xor` -/

/-- The size pass over a result n with room for k digits: from place k − 1 down to the first digit 1, or to place 0 if there is none. -/
def sizePass (n : Nat) : Nat → List Nat
  | 0 => []
  | k + 1 => if n.testBit k = true ∨ k = 0 then [k] else k :: sizePass n k

/-- It ends at the leading place of n, so it finds the width. -/
theorem sizePass_places {n k : Nat} (h : bits n ≤ k) : sizePass n k = (List.range' (bits n - 1) (k + 1 - bits n)).reverse := by
  have pn := bits_pos n
  induction k with
  | zero => omega
  | succ k ih =>
    unfold sizePass
    by_cases top : bits n = k + 1
    · have : n.testBit k = true ∨ k = 0 := by
        by_cases z : n = 0
        · subst z; rw [bits_zero] at top; right; omega
        · left; have := testBit_top z; rwa [show bits n - 1 = k by omega] at this
      rw [ite_eq_left this, top]; simp
    · have no : ¬ (n.testBit k = true ∨ k = 0) := by
        rw [testBit_above (n := n) (i := k) (by omega)]; simp; omega
      rw [ite_eq_right no, ih (by omega), show k + 1 + 1 - bits n = (k + 1 - bits n) + 1 by omega, List.range'_concat, List.reverse_append]
      simp; omega

/-- THEOREM (R + 1 steps are enough for `and`, `or` and `xor`, and all are used). R is the room that is paid for the result: min(a, b) or
max(a, b). The result may be shorter, and for `xor` with a = b > 1 it always is. The size pass goes from place R − 1 down to the leading
place of the result, the emission over the places of the result from 0 up. Both together have R + 1 places, whatever the digits are; the
first ends where the result's width shows, and the second forms the result. -/
theorem bitwise_steps_enough (x y : Nat) :
    let a := bits x
    let b := bits y
    ∀ q n R, (q, n, R) ∈ [(andQuote x y, x &&& y, min a b), (orQuote x y, x ||| y, max a b), (xorQuote x y, x ^^^ y, max a b)] →
      (sizePass n R).length + (List.range q.cons).length = R + 1 ∧
      (sizePass n R).getLast? = some (q.cons - 1) ∧ fromPlaces n (List.range q.cons) = n ∧
      q.work = a + b + R + 4 * pw a b + ((sizePass n R).length + (List.range q.cons).length) := by
  intro a b q n R hq
  have h1 := (and_range x y).2
  have h2 := or_width x y
  have h3 := (xor_range x y).2
  have pa : 1 ≤ a := bits_pos x
  have pb : 1 ≤ b := bits_pos y
  unfold xorHi at h3
  have key : ∀ n R, bits n ≤ R → (sizePass n R).length + (List.range (bits n)).length = R + 1 ∧ (sizePass n R).getLast? = some (bits n - 1) := by
    intro n R h
    have pn := bits_pos n
    rw [sizePass_places h]
    refine ⟨by simp; omega, ?_⟩
    rw [List.getLast?_reverse, show R + 1 - bits n = (R - bits n) + 1 by omega, List.range'_succ]; rfl
  simp only [List.mem_cons, Prod.mk.injEq, List.not_mem_nil, or_false] at hq
  rcases hq with ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩
  · have k := key (x &&& y) (min a b) h1
    exact ⟨k.1, k.2, fromPlaces_bits _, by simp only [andQuote] at k ⊢; rw [k.1]; rfl⟩
  · have k := key (x ||| y) (max a b) (Nat.le_of_eq h2)
    exact ⟨k.1, k.2, fromPlaces_bits _, by simp only [orQuote] at k ⊢; rw [k.1]; rfl⟩
  · have k := key (x ^^^ y) (max a b) (by split at h3 <;> omega)
    exact ⟨k.1, k.2, fromPlaces_bits _, by simp only [xorQuote] at k ⊢; rw [k.1]; rfl⟩

end LoomE4
