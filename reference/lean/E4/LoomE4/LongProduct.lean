import LoomE4.LongDivision
/-
The steps of a product x·y, for all x and y of widths a and b, with R = a + b. A list of ab + 2R steps, a machine that carries them out
digit by digit, and the proof that the product comes out.

The product is formed in columns. Column k adds the products of a digit of x at place i and a digit of y at place k − i to a sum that
already holds the carry. Closing it splits off the low digit, keeps that in a store of R places and leaves the rest as the carry. The first
part of the list, the size pass, does this for all columns; the second, the emission, only copies the kept digits.
The page says which steps there are and how many, not in which order. The order within a column and the direction of the copies are ours.
SOURCE compiler/m2/editions/E4/EDITION.md: "The ab+2R steps of a product are ab products of one digit of x and one of y, R steps that each close a column and keep its digit, and R steps of the emission."
-/
namespace LoomE4.LongProduct
open LongDivision (digitAt put value value_lt value_congr value_put testBit_value foldl_congr)

/-! ### The machine -/

/-- One step. `add i j` adds the product of digit i of x and digit j of y to the sum. `close k` splits off digit k of the product and keeps
it. `copy k` forms the cell for that digit. -/
inductive Action where
  | add (i j : Nat) | close (place : Nat) | copy (place : Nat)
deriving DecidableEq, Repr

/-- What one action hands on to the next: the sum of the column so far, the width noted (0: none yet) and the cells formed, each a place and
its digit. -/
structure Hand where
  sum : Nat
  width : Nat
  cells : List (Nat × Bool)
deriving DecidableEq, Repr

/-- The store, a digit for each place, and the hand. -/
structure Machine where
  store : Nat → Bool
  hand : Hand

/-- The note of the width, places going up: the last 1, or else place 0, counts. -/
def note (w k : Nat) (x : Bool) : Nat := if x = true ∨ k = 0 then k + 1 else w

/-- The cell for a kept digit, if its place is below the noted width. -/
def Hand.form (k : Nat) (x : Bool) (h : Hand) : Hand := if k < h.width then { h with cells := h.cells ++ [(k, x)] } else h

/-- The one digit of x, and the one of y, that an action reads, if any. -/
def Action.readsX : Action → Option Nat | .add i _ => some i | _ => none
@[inherit_doc Action.readsX] def Action.readsY : Action → Option Nat | .add _ j => some j | _ => none

/-- The one place of the store that an action reads and writes, if any. -/
def Action.place : Action → Option Nat | .add .. => none | .close k | .copy k => some k

/-- What an action does with the digit u of x, the digit v of y and the digit `old` of its place in the store: the new digit for that place, and
what is handed on. -/
def Action.act (t : Action) (u v old : Bool) (h : Hand) : Bool × Hand :=
  match t with
  | .add _ _ => (old, { h with sum := h.sum + (u && v).toNat })
  | .close k => (h.sum % 2 = 1, { h with sum := h.sum / 2, width := note h.width k (h.sum % 2 = 1) })
  | .copy k => (old, h.form k old)

/-- One step of the machine: fetch at most one digit of x, one of y and one of the store, act, write the new digit at the same place. -/
def step (x y : Nat) (M : Machine) (t : Action) : Machine :=
  let u := digitAt x t.readsX
  let v := digitAt y t.readsY
  match t.place with
  | some k => let r := t.act u v (M.store k) M.hand
              ⟨put M.store k r.1, r.2⟩
  | none => ⟨M.store, (t.act u v false M.hand).2⟩

/-- All steps of a list, one after the other. -/
def follow (x y : Nat) (l : List Action) (M : Machine) : Machine := l.foldl (step x y) M

/-! ### The list of the actions -/

/-- The places of x below a whose partner k − i is a place of y below b. -/
def partners (a b k : Nat) : List Nat := (List.range a).filter fun i => i ≤ k ∧ k - i < b

/-- The products of column k with a digit of x below place a. -/
def adds (a b k : Nat) : List Action := (partners a b k).map fun i => .add i (k - i)

/-- Column k: its products, then the closing. -/
def column (a b k : Nat) : List Action := adds a b k ++ [.close k]

/-- The size pass: all columns from 0 up to a + b − 1. -/
def sizeSteps (a b : Nat) : List Action := (List.range (a + b)).flatMap (column a b)

/-- The emission: a copy for each place, going down. -/
def emissionSteps (a b : Nat) : List Action := (List.range (a + b)).reverse.map .copy

/-- The whole list, made from the widths a and b alone. -/
def schedule (a b : Nat) : List Action := sizeSteps a b ++ emissionSteps a b

/-- The products are those of each digit of x with each digit of y. -/
theorem schedule_pairs (a b i j : Nat) : .add i j ∈ schedule a b ↔ i < a ∧ j < b := by
  simp only [schedule, sizeSteps, emissionSteps, column, adds, partners, List.mem_append, List.mem_flatMap, List.mem_map, List.mem_filter,
    List.mem_range, List.mem_reverse, List.mem_cons, List.not_mem_nil, or_false, decide_eq_true_eq]
  constructor
  · rintro (⟨k, hk, ⟨i', h, e⟩ | e⟩ | ⟨k, _, e⟩)
    · cases e; omega
    · cases e
    · cases e
  · intro h
    exact .inl ⟨i + j, by omega, .inl ⟨i, by omega, by congr 1; omega⟩⟩

/-- No action has a place above a + b − 1 in the store. -/
theorem schedule_places (a b : Nat) : ∀ t ∈ schedule a b, ∀ k, t.place = some k → k < a + b := by
  intro t ht k hk
  simp only [schedule, sizeSteps, emissionSteps, column, adds, List.mem_append, List.mem_flatMap, List.mem_map, List.mem_range, List.mem_reverse,
    List.mem_cons, List.not_mem_nil, or_false] at ht
  rcases ht with ⟨j, _, ⟨i, _, rfl⟩ | rfl⟩ | ⟨j, _, rfl⟩ <;> simp [Action.place] at hk <;> omega

/-! ### Two sums over all columns, taken in the other order: by the digits of x -/

/-- The sum of f(0), …, f(n − 1). -/
def total (f : Nat → Nat) : Nat → Nat
  | 0 => 0
  | n + 1 => total f n + f n

theorem total_add (f g : Nat → Nat) (n : Nat) : total (fun k => f k + g k) n = total f n + total g n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [total, total, total, ih]; omega

theorem total_zero (n : Nat) : total (fun _ => 0) n = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [total, ih]

/-- The sum of the products in column k. -/
def columnSum (x y a b k : Nat) : Nat := ((partners a b k).map fun i => (x.testBit i && y.testBit (k - i)).toNat).sum

theorem partners_succ (a b k : Nat) : partners (a + 1) b k = partners a b k ++ if a ≤ k ∧ k - a < b then [a] else [] := by
  rw [partners, List.range_succ, List.filter_append]; simp only [partners, List.filter_cons, List.filter_nil, decide_eq_true_eq]

/-- There are ab products. -/
theorem products_count (a b n : Nat) (h : a + b ≤ n) : total (fun k => (partners a b k).length) n = a * b := by
  have row : ∀ a n, total (fun k => (if a ≤ k ∧ k - a < b then [a] else []).length) n = min b (n - a) := by
    intro a n
    induction n with
    | zero => simp [total]
    | succ n ih => rw [total, ih]; split <;> simp <;> omega
  induction a with
  | zero => rw [show (fun k => (partners 0 b k).length) = fun _ => 0 from rfl, total_zero, Nat.zero_mul]
  | succ a ih =>
    simp only [partners_succ, List.length_append]
    rw [total_add, ih (by omega), row, Nat.succ_mul]; omega

/-- All columns, each with its weight, give the product. -/
theorem columns_total (x y a b n : Nat) (h : a + b ≤ n) : total (fun k => 2 ^ k * columnSum x y a b k) n = x % 2 ^ a * (y % 2 ^ b) := by
  have row : ∀ a n, total (fun k => 2 ^ k * ((if a ≤ k ∧ k - a < b then [a] else []).map fun i => (x.testBit i && y.testBit (k - i)).toNat).sum) n =
      2 ^ a * (x.testBit a).toNat * (y % 2 ^ min b (n - a)) := by
    intro a n
    induction n with
    | zero => simp [total, Nat.mod_one]
    | succ n ih =>
      rw [total, ih]
      split
      · next g =>
        rw [show min b (n + 1 - a) = (n - a) + 1 by omega, show min b (n - a) = n - a by omega, Nat.mod_pow_succ, ← Nat.toNat_testBit, Nat.mul_add]
        have e : 2 ^ n = 2 ^ a * 2 ^ (n - a) := by rw [← Nat.pow_add]; congr 1; omega
        rw [e]
        cases hx : x.testBit a <;> cases hy : y.testBit (n - a) <;> simp [hx, hy]
      · next g => rw [show min b (n + 1 - a) = min b (n - a) by omega]; simp
  induction a with
  | zero => rw [show (fun k => 2 ^ k * columnSum x y 0 b k) = fun _ => 0 from rfl, total_zero]; simp [Nat.mod_one]
  | succ a ih =>
    simp only [columnSum, partners_succ, List.map_append, List.sum_append, Nat.mul_add]
    rw [total_add, row, show min b (n - a) = b by omega, Nat.mod_pow_succ, Nat.add_mul, ← Nat.toNat_testBit]
    simp only [columnSum] at ih
    rw [ih (by omega)]

/-! ### The count -/

theorem size_length (a b n : Nat) : ((List.range n).flatMap (column a b)).length = total (fun k => (partners a b k).length) n + n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [List.range_succ, List.flatMap_append, List.length_append, ih, total]; simp [column, adds]; omega

/-- THEOREM (the count). With R = a + b the size pass has ab + R entries and the emission R, together ab + 2R. -/
theorem schedule_length (a b : Nat) :
    (sizeSteps a b).length = a * b + (a + b) ∧ (emissionSteps a b).length = a + b ∧ (schedule a b).length = a * b + 2 * (a + b) := by
  have h1 : (sizeSteps a b).length = a * b + (a + b) := by rw [sizeSteps, size_length, products_count a b _ (Nat.le_refl _)]
  have h2 : (emissionSteps a b).length = a + b := by simp [emissionSteps]
  refine ⟨h1, h2, ?_⟩
  rw [schedule, List.length_append, h1, h2]; omega

/-! ### The size pass -/

theorem follow_append (x y : Nat) (l l' : List Action) (M : Machine) : follow x y (l ++ l') M = follow x y l' (follow x y l M) := List.foldl_append

/-- The products of a column only change the sum. -/
theorem adds_follow (x y k : Nat) (l : List Nat) (M : Machine) :
    follow x y (l.map fun i => .add i (k - i)) M =
      ⟨M.store, { M.hand with sum := M.hand.sum + (l.map fun i => (x.testBit i && y.testBit (k - i)).toNat).sum }⟩ := by
  induction l generalizing M with
  | nil => rfl
  | cons i l ih =>
    refine (ih (step x y M (.add i (k - i)))).trans ?_
    simp only [step, Action.place, Action.act, Action.readsX, Action.readsY, digitAt, List.map_cons, List.sum_cons, Nat.add_assoc]

/-- After n columns the digits kept and the carry are the sum of these columns. The width is noted from the digits kept. -/
theorem columns_follow (x y a b n : Nat) (M : Machine) (h : M.hand.sum = 0) :
    let M' := follow x y ((List.range n).flatMap (column a b)) M
    value M'.store n + 2 ^ n * M'.hand.sum = total (fun k => 2 ^ k * columnSum x y a b k) n ∧
      M'.hand.width = (List.range n).foldl (fun w k => note w k (M'.store k)) M.hand.width ∧ M'.hand.cells = M.hand.cells := by
  induction n with
  | zero => simp [follow, value, total, h]
  | succ n ih =>
    obtain ⟨h1, h2, h3⟩ := ih
    rw [List.range_succ, List.flatMap_append, follow_append, List.flatMap_singleton, column, follow_append, adds, adds_follow]
    generalize follow x y ((List.range n).flatMap (column a b)) M = N at h1 h2 h3
    simp only [follow, List.foldl_cons, List.foldl_nil, step, Action.place, Action.act, List.foldl_append]
    refine ⟨?_, ?_, h3⟩
    · rw [value_put, total, ← h1, columnSum, Nat.pow_succ]
      generalize ((partners a b n).map fun i => (x.testBit i && y.testBit (n - i)).toNat).sum = s
      have e : (decide ((N.hand.sum + s) % 2 = 1)).toNat + 2 * ((N.hand.sum + s) / 2) = N.hand.sum + s := by
        rcases Nat.mod_two_eq_zero_or_one (N.hand.sum + s) with g | g <;> rw [g] <;> simp <;> omega
      have := congrArg (2 ^ n * ·) e
      simp only [Nat.mul_add] at this
      rw [Nat.mul_assoc]; omega
    · simp only [put, ite_true]
      rw [h2]
      congr 1
      exact foldl_congr (fun w i hi => by rw [ite_eq_right (Nat.ne_of_lt (List.mem_range.1 hi))]) _

/-- Going up, the last digit 1, or place 0, gives the width. -/
theorem width_noted {r n : Nat} (hn : 1 ≤ n) (hr : r < 2 ^ n) (w : Nat) : (List.range n).foldl (fun w k => note w k (r.testBit k)) w = bits r := by
  have up : ∀ m, 1 ≤ m → (List.range m).foldl (fun w k => note w k (r.testBit k)) w = bits (r % 2 ^ m) := by
    intro m
    induction m with
    | zero => omega
    | succ m ih =>
      intro _
      rw [List.range_succ, List.foldl_append]
      have l := Nat.mod_lt r (Nat.two_pow_pos m)
      by_cases m0 : m = 0
      · subst m0
        have := (lt_two_pow_iff_bits_le (Nat.le_refl 1)).1 (Nat.mod_lt r (Nat.two_pow_pos 1))
        have := bits_pos (r % 2 ^ 1)
        rw [show bits (r % 2 ^ (0 + 1)) = 1 by rw [Nat.zero_add]; omega]; simp [note]
      · rw [ih (by omega), List.foldl_cons, List.foldl_nil, Nat.mod_pow_succ, ← Nat.toNat_testBit]
        cases r.testBit m
        · simp [note, m0]
        · rw [bits_eq (n := r % 2 ^ m + 2 ^ m * true.toNat) (k := m) (by simp) (by rw [Nat.pow_succ]; simp; omega)]; simp [note]
  rw [up n hn, Nat.mod_eq_of_lt hr]

/-- The machine at the start: the sum is 0, nothing is noted, and the store holds anything. -/
def fresh (store : Nat → Bool) : Machine := ⟨store, ⟨0, 0, []⟩⟩

/-- THEOREM (the size pass finds the digits and keeps them). It leaves the digits of xy at the R places of the store. The width of xy is noted, no
carry is left and no cell is formed. -/
theorem size_pass_keeps (x y : Nat) (store : Nat → Bool) :
    let a := bits x
    let b := bits y
    let M' := follow x y (sizeSteps a b) (fresh store)
    (∀ k, k < a + b → M'.store k = (x * y).testBit k) ∧ M'.hand = ⟨0, bits (x * y), []⟩ := by
  intro a b M'
  obtain ⟨h1, h2, h3⟩ := columns_follow x y a b (a + b) (fresh store) rfl
  rw [columns_total x y a b _ (Nat.le_refl _), Nat.mod_eq_of_lt (lt_two_pow_bits x), Nat.mod_eq_of_lt (lt_two_pow_bits y)] at h1
  have lt : x * y < 2 ^ (a + b) := lt_two_pow_mul
  have s0 : M'.hand.sum = 0 := by
    refine Nat.eq_zero_of_not_pos fun g => ?_
    have := Nat.mul_le_mul_left (2 ^ (a + b)) g
    have : 2 ^ (a + b) * M'.hand.sum ≤ x * y := h1 ▸ Nat.le_add_left ..
    omega
  have v : value M'.store (a + b) = x * y := by
    have : value M'.store (a + b) + 2 ^ (a + b) * M'.hand.sum = x * y := h1
    rw [s0] at this; simpa using this
  have dig : ∀ k, k < a + b → M'.store k = (x * y).testBit k := fun k hk => by rw [← v, testBit_value _ hk]
  have w : M'.hand.width = bits (x * y) := by
    have px : 1 ≤ a := bits_pos x
    refine h2.trans ((foldl_congr (fun w i hi => ?_) _).trans (width_noted (by omega) lt _))
    rw [show (follow x y ((List.range (a + b)).flatMap (column a b)) (fresh store)).store i = _ from dig i (List.mem_range.1 hi)]
  refine ⟨dig, ?_⟩
  have c : M'.hand.cells = [] := h3
  rw [show M'.hand = ⟨M'.hand.sum, M'.hand.width, M'.hand.cells⟩ from rfl, s0, w, c]

/-! ### The sum of a column stays small -/

theorem columnSum_le (x y a b k : Nat) : columnSum x y a b k ≤ a := by
  induction a with
  | zero => exact Nat.le_refl 0
  | succ a ih =>
    simp only [columnSum, partners_succ, List.map_append, List.sum_append] at ih ⊢
    have : ((if a ≤ k ∧ k - a < b then [a] else []).map fun i => (x.testBit i && y.testBit (k - i)).toNat).sum ≤ 1 := by
      split
      · simp; exact Bool.toNat_le _
      · simp
    omega

/-- THEOREM (the sum fits into a field). After n columns and the products of the next one with the digits of x below place m, for each m ≤ a, the
sum is at most 2a, and so below 2^p. -/
theorem sum_small (x y b n m : Nat) (hm : m ≤ bits x) (store : Nat → Bool) :
    let a := bits x
    let s := (follow x y ((List.range n).flatMap (column a b) ++ adds m b n) (fresh store)).hand.sum
    s ≤ 2 * a ∧ s < 2 ^ pw a b := by
  intro a s
  have carry : ∀ n, (follow x y ((List.range n).flatMap (column a b)) (fresh store)).hand.sum ≤ a := by
    intro n
    induction n with
    | zero => exact Nat.zero_le a
    | succ n ih =>
      rw [List.range_succ, List.flatMap_append, follow_append, List.flatMap_singleton, column, follow_append, adds, adds_follow]
      have := columnSum_le x y a b n
      simp only [columnSum] at this
      simp only [follow, List.foldl_cons, List.foldl_nil, step, Action.place, Action.act] at ih ⊢
      omega
  have h1 : s ≤ 2 * a := by
    have := carry n
    have := columnSum_le x y m b n
    simp only [columnSum] at this
    simp only [s, follow_append, adds, adds_follow]; omega
  have := lt_two_pow_bits (2 * (a + b + 2))
  exact ⟨h1, by simp only [pw]; omega⟩

/-! ### The emission -/

/-- THEOREM (the emission only copies). None of its steps reads a digit of x or y, and it leaves the store as it is. The cells that it
forms are the digits kept in the store below the noted width. -/
theorem emission_copies (x y a b : Nat) (M : Machine) :
    let M' := follow x y (emissionSteps a b) M
    (∀ t ∈ emissionSteps a b, t.readsX = none ∧ t.readsY = none) ∧ M'.store = M.store ∧
      M'.hand = (List.range (a + b)).reverse.foldl (fun h k => h.form k (M.store k)) M.hand := by
  have same : ∀ (β : Nat → Bool) (i : Nat), put β i (β i) = β := fun β i => funext fun j => by
    unfold put; split
    · next e => rw [e]
    · rfl
  have go : ∀ (l : List Nat) (M : Machine), follow x y (l.map .copy) M = ⟨M.store, l.foldl (fun h k => h.form k (M.store k)) M.hand⟩ := by
    intro l
    induction l with
    | nil => intro M; rfl
    | cons k l ih => intro M
                     refine (ih (step x y M (.copy k))).trans ?_
                     simp only [step, Action.place, Action.act, same, List.foldl_cons]
  refine ⟨?_, by rw [emissionSteps, go], by rw [emissionSteps, go]⟩
  intro t ht
  simp only [emissionSteps, List.mem_map] at ht
  obtain ⟨k, _, rfl⟩ := ht
  exact ⟨rfl, rfl⟩

/-- A cell for each place below the width, going down. -/
theorem cells_formed (r n : Nat) (h : Hand) (hw : h.width ≤ n) :
    (List.range n).reverse.foldl (fun h k => h.form k (r.testBit k)) h =
      { h with cells := h.cells ++ (List.range h.width).reverse.map fun k => (k, r.testBit k) } := by
  have down : ∀ (m : Nat) (h : Hand), (List.range m).reverse.foldl (fun h k => h.form k (r.testBit k)) h =
      { h with cells := h.cells ++ (List.range (min m h.width)).reverse.map fun k => (k, r.testBit k) } := by
    intro m
    induction m with
    | zero => intro h; simp
    | succ m ih =>
      intro h
      rw [List.range_succ, List.reverse_append]; simp only [List.reverse_singleton, List.singleton_append, List.foldl_cons]
      rw [ih]
      simp only [Hand.form]
      split
      · next l => rw [show min (m + 1) h.width = m + 1 by omega, List.range_succ, List.reverse_append]
                  simp [show min m h.width = m by omega]
      · next l => rw [show min (m + 1) h.width = min m h.width by omega]
  rw [down n, Nat.min_eq_right hw]

/-! ### The whole product -/

/-- The number that a list of cells forms, each digit at its place. -/
def number (l : List (Nat × Bool)) : Nat := (l.map fun c => 2 ^ c.1 * c.2.toNat).sum

/-- THEOREM (the product is right, step by step, and its price is the number of its steps). Let a and b be the widths of x and y, R = a + b and
T = R + 8p. The list `schedule a b` depends on a and b alone. Whatever the store holds at the start, carrying out the list notes the
width of xy and forms exactly its digits, from the leading place down. They are as many as the construction that is paid. The list has
ab + 2R entries, and the work is a + b + R + T and these. -/
theorem product_steps (x y : Nat) (store : Nat → Bool) :
    let a := bits x
    let b := bits y
    let R := a + b
    let l := schedule a b
    let h := (follow x y l (fresh store)).hand
    h.width = bits (x * y) ∧ h.cells = ((List.range (bits (x * y))).reverse.map fun k => (k, (x * y).testBit k)) ∧
    number h.cells = x * y ∧ h.cells.length = (mulQuote x y).cons ∧
    l.length = a * b + 2 * R ∧ (mulQuote x y).work = a + b + R + (R + 8 * pw a b) + l.length := by
  intro a b R l h
  have hh : h = ⟨0, bits (x * y), (List.range (bits (x * y))).reverse.map fun k => (k, (x * y).testBit k)⟩ := by
    obtain ⟨k1, k2⟩ := size_pass_keeps x y store
    simp only [h, l, schedule, follow_append, a, b]
    rw [(emission_copies ..).2.2, k2,
      foldl_congr (l := (List.range (bits x + bits y)).reverse) (g := fun (h : Hand) k => h.form k ((x * y).testBit k))
        (fun h k hk => by rw [k1 k (List.mem_range.1 (List.mem_reverse.1 hk))]),
      cells_formed _ _ _ ((lt_two_pow_iff_bits_le (by have := bits_pos x; omega)).1 lt_two_pow_mul)]
    simp
  have hl : l.length = a * b + 2 * (a + b) := (schedule_length a b).2.2
  refine ⟨congrArg Hand.width hh, congrArg Hand.cells hh, ?_, ?_, hl, ?_⟩
  · rw [hh]
    simp only [number, List.map_map, List.map_reverse, List.sum_reverse]
    exact fromPlaces_bits (x * y)
  · rw [hh]; simp [mulQuote]
  · rw [hl]; rfl

end LoomE4.LongProduct
