import LoomE4.Width
/-
Which digits of its operands an operation on two naturals reads, as ranges, and what they are good for: they lie inside the
operands, and together with the headers they settle the event.

The source is the second table of E4-b in the page of edition 4. A record of edition 3 lists digits one by one and is not modelled
(../../E3/CHOICES.md, 16).
-/
namespace LoomE4

/-- What a range is read for: the words of the page. -/
inductive Sweep where
  | column | dividend | divisor | compare | remainder | amount | copy
deriving DecidableEq, Repr

/-- The digits of one operand, `right` or not, from a first to a last place, and what they are read for.
SOURCE compiler/m2/editions/E4/EDITION.md: "A *range* names an operand, a first digit, a last digit and a *sweep*, which is a word for what the pass does there. It means: the step schedule reads every digit from the first to the last, both included, in this direction." -/
structure Range where
  right : Bool
  first : Nat
  last : Nat
  sweep : Sweep
deriving DecidableEq, Repr

/-- The ranges of the size pass and of the emission, in the order of the record; `none` where the row has no such pass or shows none. -/
structure Digits where
  size : Option (List Range)
  stage : Option (List Range)
deriving DecidableEq, Repr

def Digits.all (d : Digits) : List Range := d.size.getD [] ++ d.stage.getD []

/-- Both operands whole, from the lowest digit up. -/
def columns (a b : Nat) : List Range := [⟨false, 0, a - 1, .column⟩, ⟨true, 0, b - 1, .column⟩]

/-- `and`, `or`, `xor`: the size pass goes down from place t − 1 to the leading place c − 1 of the result, the emission up from 0 to there,
each inside the operand's own width. -/
def bitwiseDigits (a b t c : Nat) : Digits :=
  let down (right : Bool) (v : Nat) : List Range := if min t v < c then [] else [⟨right, min t v - 1, c - 1, .column⟩]
  { size := some (down false a ++ down true b)
    stage := some [⟨false, 0, min c a - 1, .column⟩, ⟨true, 0, min c b - 1, .column⟩] }

/-- The size pass of a funded division: the dividend from the top, the divisor from the bottom, always both. The emission reads neither. `LongDivision.schedule_reads` proves that the steps read these.
SOURCE compiler/m2/editions/E4/EDITION.md: "| `divmod.funded` | operand 1, a−1 to 0, `dividend`; operand 2, 0 to b−1, `divisor` | none, as for `mul` |" -/
def divisionDigits (a b : Nat) : List Range := [⟨false, a - 1, 0, .dividend⟩, ⟨true, 0, b - 1, .divisor⟩]

/-- The table. A left shift of 0 reads no digit, also none of its amount. The size pass of a product and of a funded division keeps the digits, so their emission reads none. The highest place at which two numbers of one width differ is the leading place of x xor y. -/
def digits : PrimOp → Nat → Nat → Digits
  | .add, x, y | .sub, x, y => ⟨some (columns (bits x) (bits y)), some (columns (bits x) (bits y))⟩
  | .compare, x, y =>
    ⟨none, some (if bits x = bits y then
      [⟨false, bits x - 1, bits (x ^^^ y) - 1, .compare⟩, ⟨true, bits x - 1, bits (x ^^^ y) - 1, .compare⟩] else [])⟩
  | .band, x, y => bitwiseDigits (bits x) (bits y) (min (bits x) (bits y)) (bits (x &&& y))
  | .bor, x, y => bitwiseDigits (bits x) (bits y) (max (bits x) (bits y)) (bits (x ||| y))
  | .bxor, x, y => bitwiseDigits (bits x) (bits y) (max (bits x) (bits y)) (bits (x ^^^ y))
  | .shl, x, y =>
    if x = 0 then ⟨none, some []⟩
    else ⟨some [⟨true, bits y - 1, 0, .amount⟩], some [⟨false, 0, bits x - 1, .copy⟩]⟩
  | .shr, x, y =>
    if bits y ≤ bits (bits x) then
      ⟨some [⟨true, bits y - 1, 0, .amount⟩], some (if bits x ≤ y then [] else [⟨false, y, bits x - 1, .copy⟩])⟩
    else ⟨none, some []⟩
  | .mul, x, y =>
    ⟨some (columns (bits x) (bits y)), some []⟩
  | .divmod, x, y =>
    if y = 0 then ⟨none, none⟩
    else if bits x < bits y then ⟨none, some [⟨false, bits x - 1, 0, .remainder⟩]⟩
    else ⟨some (divisionDigits (bits x) (bits y)), some []⟩

/-- The operand that a range speaks of, and whether it has the place i. -/
def Range.of (r : Range) (x y : Nat) : Nat := if r.right then y else x
def Range.has (r : Range) (i : Nat) : Prop := min r.first r.last ≤ i ∧ i ≤ max r.first r.last

/-- THEOREM (the ranges lie inside the operands). No range names a place above the width of its operand. -/
theorem digits_inside (op : PrimOp) (x y : Nat) : ∀ r ∈ (digits op x y).all, ∀ i, r.has i → i < bits (r.of x y) := by
  have hx := bits_pos x
  have hy := bits_pos y
  have hc := (xor_range x y).2
  have hd := bits_pos (x ^^^ y)
  have hc : bits (x ^^^ y) ≤ max (bits x) (bits y) := by unfold xorHi at hc; split at hc <;> omega
  intro r hr i hi
  unfold digits at hr
  split at hr <;> (try simp only [bitwiseDigits, divisionDigits] at hr) <;> (repeat' split at hr) <;>
    simp only [Digits.all, columns, Option.getD_some, Option.getD_none, List.cons_append, List.nil_append, List.append_nil,
      List.mem_cons, List.not_mem_nil, or_false] at hr <;>
    (try exact hr.elim) <;>
    (repeat' refine Or.elim hr (fun hr => ?_) (fun hr => ?_)) <;>
    subst hr <;> simp only [Range.has, Range.of, ite_true, ite_false, Bool.false_eq_true] at hi ⊢ <;> omega

/-- Above its width a number has only zeros. -/
theorem testBit_above {n i : Nat} (h : bits n ≤ i) : n.testBit i = false :=
  Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le (lt_two_pow_bits n) (Nat.pow_le_pow_right (by decide) h))

/-- Two numbers of one width with the same digits below it are equal. -/
theorem eq_of_digits {n m : Nat} (w : bits n = bits m) (h : ∀ i, i < bits n → n.testBit i = m.testBit i) : n = m :=
  Nat.eq_of_testBit_eq fun i => by
    by_cases hi : i < bits n
    · exact h i hi
    · rw [testBit_above (by omega), testBit_above (by omega)]

/-- If two numbers differ at place d, the parts from d on decide their order. -/
theorem order_from {x y x' y' d : Nat} (hd : x.testBit d ≠ y.testBit d) (hx : x >>> d = x' >>> d) (hy : y >>> d = y' >>> d) :
    orderOf x y = orderOf x' y' := by
  have hne : x / 2 ^ d ≠ y / 2 ^ d := fun h => hd (by
    have := congrArg (fun n => n.testBit 0) h
    simpa only [← Nat.shiftRight_eq_div_pow, Nat.testBit_shiftRight, Nat.add_zero] using this)
  rw [Nat.shiftRight_eq_div_pow, Nat.shiftRight_eq_div_pow] at hx hy
  have lt : ∀ {a b : Nat}, a / 2 ^ d ≠ b / 2 ^ d → (a < b ↔ a / 2 ^ d < b / 2 ^ d) := fun {a b} h => by
    constructor
    · intro l; exact Nat.lt_of_le_of_ne (Nat.div_le_div_right (Nat.le_of_lt l)) h
    · intro l; exact Nat.lt_of_not_le fun g => absurd (Nat.div_le_div_right (c := 2 ^ d) g) (by omega)
  have e1 : (x < y) = (x' < y') := propext ((lt hne).trans (by rw [hx, hy]; exact (lt (hx ▸ hy ▸ hne)).symm))
  have n1 : x ≠ y := fun h => hne (by rw [h])
  have n2 : x' ≠ y' := fun h => hne (by rw [hx, hy, h])
  simp only [orderOf, e1, n1, n2, ite_false]

theorem shiftRight_congr {n m d : Nat} (w : bits n = bits m) (h : ∀ i, d ≤ i → i < bits n → n.testBit i = m.testBit i) : n >>> d = m >>> d :=
  Nat.eq_of_testBit_eq fun i => by
    rw [Nat.testBit_shiftRight, Nat.testBit_shiftRight]
    by_cases hi : d + i < bits n
    · exact h _ (by omega) hi
    · rw [testBit_above (by omega), testBit_above (by omega)]

/-- THEOREM (the ranges are enough). Take two pairs of naturals with the same headers, that is the same widths and zero marks. If they
have the same digits in all ranges of the first pair, the event is the same: row, work, construction, bounds and value. One value is
excepted: ⟨0, x⟩ of a division by zero, which reads no digit, since it holds x itself.
SOURCE compiler/m2/editions/E4/EDITION.md: "The width and the number that it gives must not depend on digits outside the ranges of its row, size pass and emission together." -/
theorem digits_enough (op : PrimOp) {x y x' y' : Nat} (hx : bits x = bits x') (hy : bits y = bits y') (zx : x = 0 ↔ x' = 0)
    (zy : y = 0 ↔ y' = 0) (h : ∀ r ∈ (digits op x y).all, ∀ i, r.has i → (r.of x y).testBit i = (r.of x' y').testBit i) :
    (primEvent op (.nat x) (.nat y)).1 = (primEvent op (.nat x') (.nat y')).1 ∧
      (op ≠ .divmod ∨ y ≠ 0 → (primEvent op (.nat x) (.nat y)).2 = (primEvent op (.nat x') (.nat y')).2) := by
  have px := bits_pos x
  have py := bits_pos y
  -- a range of the left or the right operand that is read whole gives that operand
  have left : (∀ i, i < bits x → ∃ r ∈ (digits op x y).all, r.right = false ∧ r.has i) → x = x' := fun H =>
    eq_of_digits hx fun i hi => by obtain ⟨r, hr, e, g⟩ := H i hi; simpa [Range.of, e] using h r hr i g
  have right : (∀ i, i < bits y → ∃ r ∈ (digits op x y).all, r.right = true ∧ r.has i) → y = y' := fun H =>
    eq_of_digits hy fun i hi => by obtain ⟨r, hr, e, g⟩ := H i hi; simpa [Range.of, e] using h r hr i g
  have both : x = x' → y = y' → (primEvent op (.nat x) (.nat y)).1 = (primEvent op (.nat x') (.nat y')).1 ∧
      (op ≠ .divmod ∨ y ≠ 0 → (primEvent op (.nat x) (.nat y)).2 = (primEvent op (.nat x') (.nat y')).2) := fun a b => by
    rw [a, b]; exact ⟨rfl, fun _ => rfl⟩
  cases op with
  | add | sub =>
    refine both (left fun i hi => ⟨⟨false, 0, bits x - 1, .column⟩, by simp [digits, Digits.all, columns], rfl, ?_⟩)
      (right fun i hi => ⟨⟨true, 0, bits y - 1, .column⟩, by simp [digits, Digits.all, columns], rfl, ?_⟩) <;>
    simp only [Range.has] <;> omega
  | mul =>
    refine both (left fun i hi => ⟨⟨false, 0, bits x - 1, .column⟩, by simp [digits, Digits.all, columns], rfl, ?_⟩)
      (right fun i hi => ⟨⟨true, 0, bits y - 1, .column⟩, by simp [digits, Digits.all, columns], rfl, ?_⟩) <;>
    simp only [Range.has] <;> omega
  | bor | bxor =>
    all_goals
      have rng := (xor_range x y).2
      have orw := or_width x y
      unfold xorHi at rng
      refine both (left fun i hi => ?_) (right fun i hi => ?_)
      all_goals
        simp only [digits, bitwiseDigits, Digits.all, Option.getD_some, List.mem_append, List.mem_cons, List.not_mem_nil, or_false]
      · first
        | (by_cases g : i < bits (x ^^^ y)
           · exact ⟨_, .inr (.inl rfl), rfl, by simp only [Range.has]; omega⟩
           · refine ⟨_, .inl (.inl (by rw [ite_eq_right (by omega)]; exact List.mem_singleton.2 rfl)), rfl, by simp only [Range.has]; omega⟩)
        | exact ⟨_, .inr (.inl rfl), rfl, by simp only [Range.has]; omega⟩
      · first
        | (by_cases g : i < bits (x ^^^ y)
           · exact ⟨_, .inr (.inr rfl), rfl, by simp only [Range.has]; omega⟩
           · refine ⟨_, .inl (.inr (by rw [ite_eq_right (by omega)]; exact List.mem_singleton.2 rfl)), rfl, by simp only [Range.has]; omega⟩)
        | exact ⟨_, .inr (.inr rfl), rfl, by simp only [Range.has]; omega⟩
  | band =>
    have rng := (and_range x y).2
    have key : x &&& y = x' &&& y' := Nat.eq_of_testBit_eq fun i => by
      rw [Nat.testBit_and, Nat.testBit_and]
      by_cases hi : i < min (bits x) (bits y)
      · simp only [digits, bitwiseDigits, Digits.all, Option.getD_some, List.mem_append, List.mem_cons, List.not_mem_nil, or_false] at h
        by_cases g : i < bits (x &&& y)
        · rw [show x.testBit i = x'.testBit i from h _ (.inr (.inl rfl)) i (by simp only [Range.has]; omega),
            show y.testBit i = y'.testBit i from h _ (.inr (.inr rfl)) i (by simp only [Range.has]; omega)]
        · rw [show x.testBit i = x'.testBit i from h ⟨false, _, _, _⟩ (.inl (.inl (by rw [ite_eq_right (by omega)]; exact List.mem_singleton.2 rfl))) i
              (by simp only [Range.has]; omega),
            show y.testBit i = y'.testBit i from h ⟨true, _, _, _⟩ (.inl (.inr (by rw [ite_eq_right (by omega)]; exact List.mem_singleton.2 rfl))) i
              (by simp only [Range.has]; omega)]
      · by_cases g : bits x ≤ i
        · rw [testBit_above g, testBit_above (n := x') (by omega)]; rfl
        · rw [testBit_above (n := y) (by omega), testBit_above (n := y') (by omega), Bool.and_false, Bool.and_false]
    simp only [primEvent, andQuote, key, hx, hy]
    exact ⟨trivial, fun _ => trivial⟩
  | shl =>
    by_cases z : x = 0
    · have z' := zx.1 z
      subst z; subst z'
      simp only [primEvent, shlQuote, ite_true, hy, Nat.zero_shiftLeft]
      exact ⟨trivial, fun _ => trivial⟩
    · refine both ?_ (right fun i hi =>
        ⟨⟨true, bits y - 1, 0, .amount⟩, by simp [digits, Digits.all, z], rfl, by simp only [Range.has]; omega⟩)
      exact left fun i hi => ⟨⟨false, 0, bits x - 1, .copy⟩, by simp [digits, Digits.all, z], rfl, by simp only [Range.has]; omega⟩
  | shr =>
    by_cases near : bits y ≤ bits (bits x)
    · have ey : y = y' := right fun i hi =>
        ⟨⟨true, bits y - 1, 0, .amount⟩, by simp [digits, Digits.all, near], rfl, by simp only [Range.has]; omega⟩
      have key : x >>> y = x' >>> y := shiftRight_congr hx fun i h1 h2 => by
        simpa [Range.of] using h ⟨false, y, bits x - 1, .copy⟩ (by simp [digits, Digits.all, near]; omega) i (by simp only [Range.has]; omega)
      subst ey
      simp only [primEvent, shrQuote, key, hx]
      exact ⟨trivial, fun _ => trivial⟩
    · have f1 : bits x < y := bits_lt_of_far (by omega)
      have f2 : bits x' < y' := bits_lt_of_far (by rw [← hx, ← hy]; omega)
      have zero : ∀ {n k : Nat}, bits n < k → n >>> k = 0 := fun {n k} g => by
        rw [Nat.shiftRight_eq_div_pow]
        exact Nat.div_eq_of_lt (Nat.lt_of_lt_of_le (lt_two_pow_bits n) (Nat.pow_le_pow_right (by decide) (by omega)))
      simp only [primEvent, shrQuote, zero f1, zero f2, ← hx, ← hy, near, ite_false,
        show max 1 (bits x - y) = 1 by omega, show max 1 (bits x - y') = 1 by omega]
      exact ⟨trivial, fun _ => trivial⟩
  | compare =>
    by_cases w : bits x = bits y
    · have w' : bits x' = bits y' := by omega
      have quote : compareQuote x y = compareQuote x' y' := by simp only [compareQuote, pw, hx, hy]
      suffices k : orderOf x y = orderOf x' y' by simp only [primEvent, quote, k]; exact ⟨trivial, fun _ => trivial⟩
      have rng := (xor_range x y).2
      have pos := bits_pos (x ^^^ y)
      unfold xorHi at rng
      have hl : ∀ i, bits (x ^^^ y) - 1 ≤ i → i < bits x → x.testBit i = x'.testBit i := fun i h1 h2 => by
        simpa [Range.of] using h ⟨false, bits x - 1, bits (x ^^^ y) - 1, .compare⟩ (by simp [digits, Digits.all, w]) i (by simp only [Range.has]; omega)
      have hr : ∀ i, bits (x ^^^ y) - 1 ≤ i → i < bits y → y.testBit i = y'.testBit i := fun i h1 h2 => by
        simpa [Range.of] using h ⟨true, bits x - 1, bits (x ^^^ y) - 1, .compare⟩ (by simp [digits, Digits.all, w]) i (by simp only [Range.has]; omega)
      by_cases e : x = y
      · have o : bits (x ^^^ y) = 1 := by rw [e, Nat.xor_self]; exact bits_zero
        rw [eq_of_digits hx fun i hi => hl i (by omega) hi, eq_of_digits hy fun i hi => hr i (by omega) hi]
      · have ne : x ^^^ y ≠ 0 := fun h0 => e (Nat.eq_of_testBit_eq fun i => by
          have := congrArg (fun n => n.testBit i) h0
          simpa [Nat.testBit_xor] using this)
        have top := testBit_top ne
        rw [Nat.testBit_xor] at top
        exact order_from (d := bits (x ^^^ y) - 1) (fun h0 => by rw [h0, Bool.xor_self] at top; cases top)
          (shiftRight_congr hx fun i a b => hl i a b) (shiftRight_congr hy fun i a b => hr i a b)
    · have w' : bits x' ≠ bits y' := by omega
      have quote : compareQuote x y = compareQuote x' y' := by simp only [compareQuote, pw, hx, hy]
      suffices k : orderOf x y = orderOf x' y' by simp only [primEvent, quote, k]; exact ⟨trivial, fun _ => trivial⟩
      rcases Nat.lt_or_gt_of_ne w with g | g
      · have a := compare_width g
        have b := compare_width (x := x') (y := y') (by omega)
        simp only [orderOf, a, b, ite_true]
      · have a := compare_width g
        have b := compare_width (x := y') (y := x') (by omega)
        simp only [orderOf, show ¬ x < y by omega, show ¬ x' < y' by omega, show x ≠ y by omega, show x' ≠ y' by omega, ite_false]
  | divmod =>
    by_cases z : y = 0
    · have z' := zy.1 z
      simp only [primEvent, divmodQuote, z, z', ite_true, hx]
      exact ⟨trivial, fun g => absurd g (by simp)⟩
    · have z' : ¬ y' = 0 := fun e => z (zy.2 e)
      by_cases s : bits x < bits y
      · have ex : x = x' := left fun i hi =>
          ⟨⟨false, bits x - 1, 0, .remainder⟩, by simp [digits, Digits.all, z, s], rfl, by simp only [Range.has]; omega⟩
        have d1 := div_short s
        have d2 := div_short (x := x') (y := y') (by omega)
        rw [← ex] at d2 ⊢
        simp only [primEvent, divmodQuote, divmodOf, z, z', d1.1, d1.2, d2.1, d2.2, ite_false, ← hy, s, ite_true]
        exact ⟨trivial, fun _ => trivial⟩
      · refine both (left fun i hi => ⟨⟨false, bits x - 1, 0, .dividend⟩, by simp [digits, Digits.all, divisionDigits, z, s], rfl, ?_⟩)
          (right fun i hi => ⟨⟨true, 0, bits y - 1, .divisor⟩, by simp [digits, Digits.all, divisionDigits, z, s], rfl, ?_⟩) <;>
        simp only [Range.has] <;> omega

end LoomE4
