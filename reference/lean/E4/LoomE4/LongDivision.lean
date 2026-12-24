import LoomE4.Steps
/-
The steps of a funded division, that is of x by y with y > 0 and at least as many digits in x as in y. The page's own file
DIVISION-PRICE.md fixes them. This file writes them down as a list, lets a machine carry them out one by one, digit by digit, and
proves that quotient and remainder come out and that there are exactly γ of them.

* `Action` is one step, `schedule a b` the list of all of them. It is made from the two widths alone.
* The first part of the list, the size pass, finds the digits of quotient and remainder and keeps them: those of the quotient in a store
  of K places, those of the remainder in the buffer. The second part, the emission, only copies them.
* `Action.act` says what one action does. It is handed at most one digit of n, at most one of d and the one digit that stands at its own
  spot of buffer or store, as three `Bool`s; n, d, buffer and store themselves it never sees. `step` fetches these digits and writes one digit back.
* `division_steps` is the main theorem, `size_pass_keeps` and `emission_copies` say what each part does, `buffer_enough` is the one on
  the buffer, `schedule_reads` the one on the digits read.

n is the dividend, d the divisor, a and b their widths. B = b + 1 is the length of the buffer, K = a − b + 1 the number of rounds.
That one action counts as one step is the unit of the page and no theorem.
-/
namespace LoomE4.LongDivision

/-! ### The machine -/

/-- One step. `load i` fills place i of the buffer. `column k i` is the column at place i of the sweep of round k, which shifts and adds or
subtracts. `quotient k` settles digit k of the quotient and keeps it in the store, `remainder i` settles digit i of the remainder, which
stays in the buffer. `copyQ k` and `copyR i` form a cell from a digit that was kept. `head` and `slot` form the pair. -/
inductive Action where
  | load (place : Nat) | column (round place : Nat) | quotient (place : Nat) | remainder (place : Nat)
  | copyQ (place : Nat) | copyR (place : Nat) | head | slot (second : Bool)
deriving DecidableEq, Repr

/-- What an action can form: one digit of the quotient or of the remainder, the head of the pair, one of its two slots. -/
inductive Cell where
  | quotient (place : Nat) (digit : Bool) | remainder (place : Nat) (digit : Bool) | head | slot (second : Bool)
deriving DecidableEq, Repr

/-- What is noted for good: the widths found for quotient and remainder (0: none yet), and the cells formed so far. -/
structure Notes where
  widthQ : Nat
  widthR : Nat
  cells : List Cell
deriving DecidableEq, Repr

/-- What one action hands on to the next: the sign, that is the digit at place b of the buffer when a sweep begins; the carry; the
digit that the last place had before it was overwritten; and the notes. -/
structure Hand where
  sign : Bool
  carry : Bool
  kept : Bool
  notes : Notes
deriving DecidableEq, Repr

/-- Buffer and store, a digit for each place, and the hand. That no more than b + 1 places of the one and K of the other are used is a
theorem (`schedule_spots`). -/
structure Machine where
  buffer : Nat → Bool
  store : Nat → Bool
  hand : Hand

/-- A place of the buffer or of the store. -/
inductive Spot where
  | buffer (place : Nat) | store (place : Nat)
deriving DecidableEq, Repr

/-- The low and the high digit of the sum of three digits. -/
def lowDigit (u v w : Bool) : Bool := (u.toNat + v.toNat + w.toNat) % 2 = 1
@[inherit_doc lowDigit] def highDigit (u v w : Bool) : Bool := 2 ≤ u.toNat + v.toNat + w.toNat

/-- Digit x of place k of the quotient, places going down: the first 1, or else place 0, gives the width.
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "If no width of q is noted yet, and x = 1 or k = 0, note k+1. Put x at place k of the store." -/
def Notes.quotient (k : Nat) (x : Bool) (N : Notes) : Notes := if N.widthQ = 0 ∧ (x = true ∨ k = 0) then { N with widthQ := k + 1 } else N

/-- Digit x of place i of the remainder, places going up: the last 1, or else place 0, gives the width.
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "If it is 1 or the place is 0, note place+1, in place of an earlier note." -/
def Notes.remainder (i : Nat) (x : Bool) (N : Notes) : Notes := if x = true ∨ i = 0 then { N with widthR := i + 1 } else N

/-- The copy of a kept digit, if its place is below the noted width.
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "if the place is below the noted width of q, form that digit's cell of q." -/
def Notes.copyQ (k : Nat) (x : Bool) (N : Notes) : Notes := if k < N.widthQ then { N with cells := N.cells ++ [.quotient k x] } else N

/-- SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "if the place is below the noted width of r, form that digit's cell of r." -/
def Notes.copyR (i : Nat) (x : Bool) (N : Notes) : Notes := if i < N.widthR then { N with cells := N.cells ++ [.remainder i x] } else N

def Notes.form (c : Cell) (N : Notes) : Notes := { N with cells := N.cells ++ [c] }

/-- The one place of buffer or store that an action reads and writes, if any. -/
def Action.spot : Action → Option Spot
  | .load i | .column _ i | .remainder i | .copyR i => some (.buffer i)
  | .quotient k | .copyQ k => some (.store k)
  | .head | .slot _ => none

/-- The one digit of n that an action reads, if any.
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "Place i, for i = b−2 down to 0, gets n[i+K]." -/
def Action.readsN (b K : Nat) : Action → Option Nat
  | .load i => if i + 1 < b then some (i + K) else none
  | .column k i => if i = 0 then some k else none
  | _ => none

/-- The one digit of d that an action reads, if any. The remainder reads d only if the sign is 1.
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "At place b nothing is read from d. Its digit there is 0, so 1 is added there if d is subtracted, and 0 if d is added." -/
def Action.readsD (b : Nat) (sign : Bool) : Action → Option Nat
  | .column _ i => if i < b then some i else none
  | .remainder i => if sign then some i else none
  | _ => none

/-- What an action does. x is the digit of n that it reads, y that of d (0 if it reads none), old the digit that its spot has.
The result is the new digit for that spot and what is handed on. The two copies leave the digit as it is.
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "The action at place i takes three digits: the digit that place i−1 had when the round began (at place 0 the digit n[k]); the digit d[i], turned over (1 for 0, 0 for 1) if d is subtracted; and the carry, which at place 0 is 1 if d is subtracted and 0 if it is added."
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "The low digit of their sum becomes the digit of place i, the high one is the carry for place i+1. The digit that place i had is kept for place i+1."
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "The quotient digit x of place k is 1 if the sign is now 0, else 0."
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "If the sign is 1, d is added: the digit of place i becomes the low digit of the sum of itself, d[i] and the carry, which begins as 0" -/
def Action.act (b : Nat) (t : Action) (x y old : Bool) (h : Hand) : Bool × Hand :=
  match t with
  | .load i => (x, { h with sign := if i = b then x else h.sign })
  | .column _ i =>
    let u := if i = 0 then x else h.kept
    let v := if h.sign then y else !y
    let c := if i = 0 then !h.sign else h.carry
    (lowDigit u v c, { h with sign := if i = b then lowDigit u v c else h.sign, carry := highDigit u v c, kept := old })
  | .quotient k => (!h.sign, { h with notes := h.notes.quotient k (!h.sign) })
  | .remainder i =>
    let c := if i = 0 then false else h.carry
    let new := if h.sign then lowDigit old y c else old
    (new, { h with carry := highDigit old y c, notes := h.notes.remainder i new })
  | .copyQ k => (old, { h with notes := h.notes.copyQ k old })
  | .copyR i => (old, { h with notes := h.notes.copyR i old })
  | .head => (old, { h with notes := h.notes.form .head })
  | .slot second => (old, { h with notes := h.notes.form (.slot second) })

/-- A digit of a number at a place that may be missing. -/
def digitAt (n : Nat) : Option Nat → Bool
  | some i => n.testBit i
  | none => false

/-- Buffer or store with another digit at one place, and nothing else changed. -/
def put (β : Nat → Bool) (i : Nat) (x : Bool) : Nat → Bool := fun j => if j = i then x else β j

/-- One step of the machine: fetch at most one digit of n, one of d and one of buffer or store, act, write the new digit at the same spot. -/
def step (b K n d : Nat) (M : Machine) (t : Action) : Machine :=
  let x := digitAt n (t.readsN b K)
  let y := digitAt d (t.readsD b M.hand.sign)
  match t.spot with
  | some (.buffer i) => let r := t.act b x y (M.buffer i) M.hand
                        ⟨put M.buffer i r.1, M.store, r.2⟩
  | some (.store k) => let r := t.act b x y (M.store k) M.hand
                       ⟨M.buffer, put M.store k r.1, r.2⟩
  | none => ⟨M.buffer, M.store, (t.act b x y false M.hand).2⟩

/-- All steps of a list, one after the other. -/
def follow (b K n d : Nat) (l : List Action) (M : Machine) : Machine := l.foldl (step b K n d) M

/-! ### The list of the actions -/

/-- (i) SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "One sweep, places B−1 down to 0 of the buffer, B actions." -/
def loads (b : Nat) : List Action := (List.range (b + 1)).reverse.map .load

/-- (ii) SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "One sweep up, places 0 to B−1, B actions." -/
def round (b k : Nat) : List Action := (List.range (b + 1)).map (.column k) ++ [.quotient k]

/-- (iii) SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "One sweep up, places 0 to b−1 of the buffer, b actions." -/
def remainders (b : Nat) : List Action := (List.range b).map .remainder

/-- The rounds from K − 1 down to k. -/
def roundsTo (b K k : Nat) : List Action := (List.range' k (K - k)).reverse.flatMap (round b)

/-- SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "The *size pass* is (i), (ii), (iii) in this order."
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "K rounds, for k = K−1 down to 0." -/
def sizeSteps (b K : Nat) : List Action := loads b ++ roundsTo b K 0 ++ remainders b

/-- (iv) SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "K actions, places K−1 down to 0 of the store"
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "Then b actions, places b−1 down to 0 of the buffer"
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "Then three actions for the pair: form the head, the slot for q, the slot for r." -/
def emissionSteps (b K : Nat) : List Action :=
  (List.range K).reverse.map .copyQ ++ (List.range b).reverse.map .copyR ++ [.head, .slot false, .slot true]

/-- The whole list, made from the widths a and b alone. -/
def schedule (a b : Nat) : List Action := sizeSteps b (a - b + 1) ++ emissionSteps b (a - b + 1)

/-! ### Each action touches one place, and the list has γ entries -/

/-- An action changes buffer and store at its own spot at most. -/
theorem step_one_place (b K n d : Nat) (M : Machine) (t : Action) (j : Nat) :
    (t.spot ≠ some (.buffer j) → (step b K n d M t).buffer j = M.buffer j) ∧
      (t.spot ≠ some (.store j) → (step b K n d M t).store j = M.store j) := by
  unfold step
  constructor <;> intro h <;> split <;> first | rfl | (next i e => simp only [put]; rw [ite_eq_right]; rintro rfl; exact h e)

/-- THEOREM (b + 1 places and K). No action of the list has a place above b in the buffer or above K − 1 in the store, whatever the operands are. -/
theorem schedule_spots (a b : Nat) : ∀ t ∈ schedule a b, ∀ i,
    (t.spot = some (.buffer i) → i < b + 1) ∧ (t.spot = some (.store i) → i < a - b + 1) := by
  intro t ht i
  simp only [schedule, sizeSteps, emissionSteps, loads, roundsTo, round, remainders, List.mem_append, List.mem_map, List.mem_flatMap,
    List.mem_reverse, List.mem_range, List.mem_range'_1, List.mem_cons, List.not_mem_nil, or_false] at ht
  rcases ht with ((⟨j, _, rfl⟩ | ⟨k, _, ⟨j, _, rfl⟩ | rfl⟩) | ⟨j, _, rfl⟩) | (⟨j, _, rfl⟩ | ⟨j, _, rfl⟩) | rfl | rfl | rfl <;>
    simp [Action.spot] <;> omega

theorem flatMap_length {α β : Type} (f : α → List β) (c : Nat) (l : List α) (h : ∀ x, (f x).length = c) :
    (l.flatMap f).length = l.length * c := by
  induction l with
  | nil => simp
  | cons x l ih => rw [List.flatMap_cons, List.length_append, ih, h, List.length_cons, Nat.succ_mul, Nat.add_comm]

/-- The size pass has B + K(B + 1) + b entries, the emission K + b + 3. -/
theorem parts_length (b K : Nat) :
    (sizeSteps b K).length = (b + 1) + K * ((b + 1) + 1) + b ∧ (emissionSteps b K).length = K + b + 3 := by
  constructor
  · simp only [sizeSteps, List.length_append, loads, remainders, roundsTo]
    rw [flatMap_length _ (b + 1 + 1) _ (fun k => by simp [round])]
    simp
  · simp [emissionSteps]; omega

/-- THEOREM (the count). With B = b + 1, K = a − b + 1 and R = a + 4 the list has exactly B + K(B + 1) + b + R entries, if a ≥ b. -/
theorem schedule_length {a b : Nat} (h : b ≤ a) :
    (schedule a b).length = (b + 1) + (a - b + 1) * ((b + 1) + 1) + b + (a + 4) := by
  rw [schedule, List.length_append, (parts_length _ _).1, (parts_length _ _).2]; omega

/-! ### Numbers from digits -/

/-- The number formed by the digits at the places below m. -/
def value (β : Nat → Bool) : Nat → Nat
  | 0 => 0
  | m + 1 => value β m + 2 ^ m * (β m).toNat

theorem value_lt (β : Nat → Bool) (m : Nat) : value β m < 2 ^ m := by
  induction m with
  | zero => exact Nat.zero_lt_one
  | succ m ih => rw [value, Nat.pow_succ]; cases β m <;> simp <;> omega

theorem value_congr {β γ : Nat → Bool} {m : Nat} (h : ∀ i, i < m → β i = γ i) : value β m = value γ m := by
  induction m with
  | zero => rfl
  | succ m ih => rw [value, value, ih fun i hi => h i (by omega), h m (by omega)]

/-- The digits of a number below place m give the number modulo 2^m. -/
theorem value_testBit (n m : Nat) : value n.testBit m = n % 2 ^ m := by
  induction m with
  | zero => simp [value, Nat.mod_one]
  | succ m ih => rw [value, ih, Nat.mod_pow_succ, Nat.toNat_testBit]

/-- The digits stand at their places. -/
theorem testBit_value (β : Nat → Bool) {m i : Nat} (h : i < m) : (value β m).testBit i = β i := by
  induction m with
  | zero => omega
  | succ m ih =>
    rw [value]
    by_cases e : i = m
    · subst e
      rw [Nat.add_comm, Nat.testBit_two_pow_mul_add _ (value_lt β i)]; simp
      cases β i <;> simp
    · rw [Nat.add_comm, Nat.testBit_two_pow_mul_add _ (value_lt β m), ite_eq_left (by omega : i < m)]
      exact ih (by omega)

/-- Shifted by one place, with x at place 0. -/
def shift (β : Nat → Bool) (x : Bool) (i : Nat) : Bool := if i = 0 then x else β (i - 1)

theorem value_shift (β : Nat → Bool) (x : Bool) (m : Nat) : value (shift β x) (m + 1) = x.toNat + 2 * value β m := by
  induction m with
  | zero => simp [value, shift]
  | succ m ih => rw [value, ih, value, Nat.pow_succ]; simp only [shift, Nat.add_sub_cancel, Nat.succ_ne_zero, ite_false]
                 rw [Nat.mul_add, Nat.mul_right_comm, Nat.mul_comm (2 ^ m * _) 2]; omega

/-- All digits turned over: what is missing to 2^m − 1. -/
theorem value_not (β : Nat → Bool) (m : Nat) : value (fun i => !β i) m + value β m + 1 = 2 ^ m := by
  induction m with
  | zero => rfl
  | succ m ih => rw [value, value, Nat.pow_succ]; cases β m <;> simp <;> omega

/-- The number that the buffer stands for: place b counts −2^b.
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "With sign 0 the buffer stands for its value, with sign 1 for its value − 2^B, a number below 0." -/
def signed (b : Nat) (β : Nat → Bool) : Int := (value β b : Int) - 2 ^ b * (β b).toNat

/-- It is the value of all b + 1 places, less 2^(b+1) if the digit at place b is 1. -/
theorem signed_eq (b : Nat) (β : Nat → Bool) : signed b β = (value β (b + 1) : Int) - 2 ^ (b + 1) * (β b).toNat := by
  rw [signed, value]; cases β b <;> simp [Int.pow_succ] <;> omega

/-! ### The sweeps -/

theorem follow_append (b K n d : Nat) (l l' : List Action) (M : Machine) : follow b K n d (l ++ l') M = follow b K n d l' (follow b K n d l M) :=
  List.foldl_append

theorem digit_sum (u v w : Bool) : (lowDigit u v w).toNat + 2 * (highDigit u v w).toNat = u.toNat + v.toNat + w.toNat := by
  cases u <;> cases v <;> cases w <;> rfl

theorem value_put (β : Nat → Bool) (m : Nat) (x : Bool) : value (put β m x) (m + 1) = value β m + 2 ^ m * x.toNat := by
  rw [value, value_congr (γ := β) fun i hi => by simp only [put]; rw [ite_eq_right (by omega)]]; simp [put]

theorem foldl_congr {α β : Type} {f g : α → β → α} {l : List β} (h : ∀ A, ∀ i ∈ l, f A i = g A i) (A : α) : l.foldl f A = l.foldl g A := by
  induction l generalizing A with
  | nil => rfl
  | cons i l ih => rw [List.foldl_cons, List.foldl_cons, h A i (List.mem_cons_self ..), ih fun A j hj => h A j (List.mem_cons_of_mem _ hj)]

/-- One more place of a sum by columns. -/
theorem add_place {m s t c u v r w e : Nat} (h : s + 2 ^ m * c = t) (h' : u + 2 * v = r + w + c) (he : e = 2 ^ m * r + 2 ^ m * w) :
    (s + 2 ^ m * u) + 2 ^ (m + 1) * v = t + e := by
  have := congrArg (2 ^ m * ·) h'
  simp only [Nat.mul_add] at this
  rw [Nat.pow_succ, Nat.mul_assoc]; omega

/-- (i) The load. Afterwards the places from 0 to b stand as they should, the sign is 0 and nothing is noted. -/
theorem loads_follow (b K n d : Nat) (M : Machine) :
    let M' := follow b K n d (loads b) M
    (∀ i, i ≤ b → M'.buffer i = digitAt n (if i + 1 < b then some (i + K) else none)) ∧ M'.hand.sign = false ∧
      M'.hand.notes = M.hand.notes := by
  have low : ∀ m, m ≤ b → ∀ M : Machine,
      let M' := follow b K n d ((List.range m).reverse.map .load) M
      (∀ i, M'.buffer i = if i < m then digitAt n (if i + 1 < b then some (i + K) else none) else M.buffer i) ∧
        M'.hand.sign = M.hand.sign ∧ M'.hand.notes = M.hand.notes := by
    intro m
    induction m with
    | zero => intro _ M; exact ⟨fun i => by simp [follow], rfl, rfl⟩
    | succ m ih =>
      intro hm M
      rw [List.range_succ, List.reverse_append]
      obtain ⟨h1, h2, h3⟩ := ih (by omega) (step b K n d M (.load m))
      refine ⟨fun i => (h1 i).trans ?_, h2.trans ?_, h3⟩
      · simp only [step, Action.spot, Action.act, Action.readsN, put]
        by_cases e : i = m
        · subst e; simp
        · by_cases l : i < m
          · rw [ite_eq_left l, ite_eq_left (show i < m + 1 by omega)]
          · rw [ite_eq_right l, ite_eq_right e, ite_eq_right (by omega)]
      · simp only [step, Action.spot, Action.act]; rw [ite_eq_right (by omega)]
  intro M'
  have e : M' = follow b K n d ((List.range b).reverse.map .load) (step b K n d M (.load b)) := by
    simp only [M', loads]; rw [List.range_succ, List.reverse_append]; rfl
  obtain ⟨h1, h2, h3⟩ := low b (Nat.le_refl b) (step b K n d M (.load b))
  rw [e]
  refine ⟨fun i hi => (h1 i).trans ?_, h2.trans ?_, h3⟩
  · split
    · rfl
    · obtain rfl : i = b := by omega
      simp [step, Action.spot, Action.act, Action.readsN, put]
  · simp only [step, Action.spot, Action.act, Action.readsN, ite_true]; rw [ite_eq_right (by omega)]; rfl

/-- (ii) The sweep of round k, after the places below m. The places done and the carry are the sum of the shifted buffer and of d, or of d
turned over and 1. Once place b is done the sign is its new digit. -/
theorem columns_follow {b d : Nat} (hd : d < 2 ^ b) (K n k : Nat) (M : Machine) (m : Nat) (hm : m ≤ b + 1) :
    let M' := follow b K n d ((List.range m).map (.column k)) M
    let σ := M.hand.sign
    (∀ i, m ≤ i → M'.buffer i = M.buffer i) ∧ (M'.hand.sign = if m = b + 1 then M'.buffer b else σ) ∧
      M'.hand.notes = M.hand.notes ∧ (0 < m → M'.hand.kept = M.buffer (m - 1)) ∧
      value M'.buffer m + 2 ^ m * (if m = 0 then !σ else M'.hand.carry).toNat =
        value (shift M.buffer (n.testBit k)) m + value (fun i => if σ then d.testBit i else !d.testBit i) m + (!σ).toNat := by
  induction m with
  | zero => simp [follow, value]
  | succ m ih =>
    obtain ⟨h1, h2, h3, h4, h5⟩ := ih (by omega)
    rw [List.range_succ, List.map_append, List.map_singleton, follow_append]
    generalize follow b K n d ((List.range m).map (.column k)) M = N at h1 h2 h3 h4 h5
    rw [ite_eq_right (by omega)] at h2
    have dig : digitAt d (if m < b then some m else none) = d.testBit m := by
      split
      · rfl
      · rw [Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le hd (Nat.pow_le_pow_right (by decide) (by omega)))]; rfl
    have inc : (if m = 0 then digitAt n (if m = 0 then some k else none) else N.hand.kept) = shift M.buffer (n.testBit k) m := by
      unfold shift; split
      · rfl
      · exact h4 (by omega)
    simp only [follow, List.foldl_cons, List.foldl_nil, step, Action.spot, Action.act, Action.readsN, Action.readsD, dig, inc, h2]
    refine ⟨fun i hi => ?_, ?_, h3, fun _ => ?_, ?_⟩
    · simp only [put]; rw [ite_eq_right (by omega)]; exact h1 i (by omega)
    · by_cases e : m = b
      · subst e; simp [put]
      · rw [ite_eq_right e, ite_eq_right (by omega)]
    · rw [Nat.add_sub_cancel]; exact h1 m (Nat.le_refl m)
    · rw [value_put, ite_eq_right (Nat.succ_ne_zero m), value, value]
      refine (add_place h5 (digit_sum _ _ _) rfl).trans ?_
      omega

/-- (iii) The remainder's sweep, after the places below m. If the sign is 1, the places done and the carry are the sum with d, else nothing changes. -/
theorem remainders_follow (b K n d : Nat) (M : Machine) (m : Nat) :
    let M' := follow b K n d ((List.range m).map .remainder) M
    let σ := M.hand.sign
    (∀ i, m ≤ i → M'.buffer i = M.buffer i) ∧ M'.hand.sign = σ ∧
      M'.hand.notes = (List.range m).foldl (fun A i => A.remainder i (M'.buffer i)) M.hand.notes ∧
      (σ = false → value M'.buffer m = value M.buffer m) ∧
      (σ = true → value M'.buffer m + 2 ^ m * (if m = 0 then false else M'.hand.carry).toNat = value M.buffer m + value d.testBit m) := by
  induction m with
  | zero => simp [follow, value]
  | succ m ih =>
    obtain ⟨h1, h2, h3, h4, h5⟩ := ih
    rw [List.range_succ, List.map_append, List.map_singleton, follow_append]
    generalize follow b K n d ((List.range m).map .remainder) M = M₁ at h1 h2 h3 h4 h5
    simp only [follow, List.foldl_cons, List.foldl_nil, step, Action.spot, Action.act, Action.readsD, h2, List.foldl_append]
    refine ⟨fun i hi => ?_, trivial, ?_, fun s => ?_, fun s => ?_⟩
    · simp only [put]; rw [ite_eq_right (by omega)]; exact h1 i (by omega)
    · simp only [put, ite_true]
      rw [h3]
      congr 1
      exact foldl_congr (fun A i hi => by rw [ite_eq_right (Nat.ne_of_lt (List.mem_range.1 hi))]) _
    · rw [value_put, value, h4 s, s, h1 m (Nat.le_refl m)]; rfl
    · rw [value_put, ite_eq_right (Nat.succ_ne_zero m), value, value, s]
      refine (add_place (h5 s) (digit_sum _ _ _) rfl).trans ?_
      simp only [ite_true, digitAt, h1 m (Nat.le_refl m)]
      omega

/-! ### What holds between the rounds -/

/-- Steps that have no spot in the store leave it alone. -/
theorem follow_store (b K n d : Nat) (l : List Action) (h : ∀ t ∈ l, ∀ i, t.spot ≠ some (.store i)) (M : Machine) :
    (follow b K n d l M).store = M.store := by
  induction l generalizing M with
  | nil => rfl
  | cons t l ih =>
    refine (ih (fun u hu => h u (List.mem_cons_of_mem _ hu)) (step b K n d M t)).trans (funext fun i => ?_)
    exact (step_one_place b K n d M t i).2 (h t (List.mem_cons_self ..) i)

/-- After the digits of n down to place k have come in, v is the number that they form. The buffer stands for v mod d, or for that less d,
and the sign says which. -/
def Between (b n d k : Nat) (M : Machine) : Prop :=
  M.hand.sign = M.buffer b ∧ signed b M.buffer = (n / 2 ^ k % d : Nat) - (if M.hand.sign then (d : Int) else 0)

/-- So the signed value lies from −d to below d. -/
theorem Between.inside {b n d k : Nat} {M : Machine} (hd : 0 < d) (h : Between b n d k M) :
    -(d : Int) ≤ signed b M.buffer ∧ signed b M.buffer < d := by
  have := Nat.mod_lt (n / 2 ^ k) hd
  rw [h.2]; split <;> omega

/-- One more digit x of the dividend. The new remainder is 2r + x, or that less d, and the new digit of the quotient says which. -/
theorem next_digit {d : Nat} (hd : 0 < d) (n k : Nat) :
    let r := n / 2 ^ (k + 1) % d
    let t := 2 * r + (n.testBit k).toNat
    (d ≤ t → n / 2 ^ k % d + d = t ∧ (n / d).testBit k = true) ∧ (t < d → n / 2 ^ k % d = t ∧ (n / d).testBit k = false) := by
  intro r t
  have hr : r < d := Nat.mod_lt _ hd
  have hv : n / 2 ^ k = 2 * (n / 2 ^ (k + 1)) + (n.testBit k).toNat := by
    rw [Nat.toNat_testBit, Nat.pow_succ, ← Nat.div_div_eq_div_mul]; omega
  have hq := Nat.div_add_mod (n / 2 ^ (k + 1)) d
  have x1 : (n.testBit k).toNat ≤ 1 := Bool.toNat_le _
  have dig : (n / d).testBit k = decide ((n / 2 ^ k / d) % 2 = 1) := by
    rw [Nat.testBit_eq_decide_div_mod_eq, Nat.div_div_eq_div_mul, Nat.div_div_eq_div_mul, Nat.mul_comm]
  have two : ∀ q s, n / 2 ^ k = d * q + s → s < d → n / 2 ^ k / d = q ∧ n / 2 ^ k % d = s := fun q s e h => by
    have := (divmod_right (n / 2 ^ k) d).2.2.1 hd
    exact ⟨(this.2 q s e h).1.symm, (this.2 q s e h).2.symm⟩
  have e2 := Nat.mul_left_comm d 2 (n / 2 ^ (k + 1) / d)
  constructor
  · intro h
    obtain ⟨a, c⟩ := two (2 * (n / 2 ^ (k + 1) / d) + 1) (t - d) (by rw [Nat.mul_add, e2]; omega) (by omega)
    exact ⟨by omega, by rw [dig, a]; simp⟩
  · intro h
    obtain ⟨a, c⟩ := two (2 * (n / 2 ^ (k + 1) / d)) t (by rw [e2]; omega) h
    exact ⟨c, by rw [dig, a]; simp⟩

theorem loads_between {b K n d : Nat} (hb : 1 ≤ b) (hd : 2 ^ (b - 1) ≤ d) (hn : n < 2 ^ (b - 1 + K)) (M : Machine) :
    Between b n d K (follow b K n d (loads b) M) ∧ (follow b K n d (loads b) M).hand.notes = M.hand.notes := by
  obtain ⟨h1, h2, h3⟩ := loads_follow b K n d M
  have lt : n / 2 ^ K < 2 ^ (b - 1) := (Nat.div_lt_iff_lt_mul (Nat.two_pow_pos K)).2 (by rwa [← Nat.pow_add])
  have dig : ∀ i, i ≤ b → (follow b K n d (loads b) M).buffer i = (n / 2 ^ K).testBit i := fun i hi => by
    rw [h1 i hi]
    split
    · rw [Nat.testBit_div_two_pow, Nat.add_comm]; rfl
    · rw [Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le lt (Nat.pow_le_pow_right (by decide) (by omega)))]; rfl
  have top : (n / 2 ^ K).testBit b = false :=
    Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le lt (Nat.pow_le_pow_right (by decide) (by omega)))
  have small : n / 2 ^ K < 2 ^ b := Nat.lt_of_lt_of_le lt (Nat.pow_le_pow_right (by decide) (by omega))
  refine ⟨⟨by rw [h2, dig b (Nat.le_refl b), top], ?_⟩, h3⟩
  rw [signed, dig b (Nat.le_refl b), top, h2, value_congr fun i hi => dig i (by omega), value_testBit, Nat.mod_eq_of_lt small,
    Nat.mod_eq_of_lt (by omega : n / 2 ^ K < d)]
  simp

/-- One round: the sweep brings in digit k of n, and the quotient's digit k is the right one. It goes to place k of the store. -/
theorem round_between {b d : Nat} (hd : 0 < d) (hb : d < 2 ^ b) (K n k : Nat) {M : Machine} (h : Between b n d (k + 1) M) :
    let M' := follow b K n d (round b k) M
    Between b n d k M' ∧ M'.hand.notes = M.hand.notes.quotient k ((n / d).testBit k) ∧ M'.store = put M.store k ((n / d).testBit k) := by
  obtain ⟨_, h2, h3, _, h5⟩ := columns_follow hb K n k M (b + 1) (Nat.le_refl _)
  have h6 := follow_store b K n d ((List.range (b + 1)).map (.column k)) (by simp [Action.spot]) M
  simp only [round, follow_append]
  generalize follow b K n d ((List.range (b + 1)).map (.column k)) M = S at h2 h3 h5 h6
  rw [ite_eq_left rfl] at h2
  rw [ite_eq_right (Nat.succ_ne_zero b), value_shift] at h5
  -- d is added, or 2^(b+1) − d
  have hD : (value (fun i => if M.hand.sign then d.testBit i else !d.testBit i) (b + 1) + (!M.hand.sign).toNat : Nat) +
      (if M.hand.sign then 0 else d) = if M.hand.sign then d else 2 ^ (b + 1) := by
    have big : d % 2 ^ (b + 1) = d := Nat.mod_eq_of_lt (by rw [Nat.pow_succ]; omega)
    cases M.hand.sign
    · have := value_not d.testBit (b + 1)
      rw [value_testBit, big] at this
      simpa using (by omega : value (fun i => !d.testBit i) (b + 1) + 1 + d = 2 ^ (b + 1))
    · simp [value_testBit, big]
  have hs := h.2
  rw [signed, ← h.1] at hs
  obtain ⟨n1, n2⟩ := next_digit hd n k
  have hr : n / 2 ^ (k + 1) % d < d := Nat.mod_lt _ hd
  have x1 : (n.testBit k).toNat ≤ 1 := Bool.toNat_le _
  have vl := value_lt S.buffer b
  have p : (2 : Nat) ^ (b + 1) = 2 * 2 ^ b := by rw [Nat.pow_succ, Nat.mul_comm]
  have pc : ((2 ^ b : Nat) : Int) = 2 ^ b := by simp
  rw [← pc] at hs
  rw [value, p] at h5
  rw [p] at hD
  generalize n / 2 ^ (k + 1) % d = r at hs n1 n2 hr
  generalize e : n / 2 ^ k % d = r' at n1 n2
  generalize value (fun i => if M.hand.sign then d.testBit i else !d.testBit i) (b + 1) = D at h5 hD
  generalize (2 : Nat) ^ b = P at *
  have key : (value S.buffer b : Int) - P * (S.buffer b).toNat = r' - (if S.buffer b then (d : Int) else 0) ∧
      (n / d).testBit k = !S.buffer b := by
    by_cases t : d ≤ 2 * r + (n.testBit k).toNat
    · obtain ⟨a, c⟩ := n1 t
      rw [c]
      cases hS : S.buffer b <;> cases hM : M.hand.sign <;> cases hC : S.hand.carry <;> simp [hS, hM, hC] at h5 hD hs ⊢ <;> omega
    · obtain ⟨a, c⟩ := n2 (by omega)
      rw [c]
      cases hS : S.buffer b <;> cases hM : M.hand.sign <;> cases hC : S.hand.carry <;> simp [hS, hM, hC] at h5 hD hs ⊢ <;> omega
  simp only [follow, List.foldl_cons, List.foldl_nil, step, Action.spot, Action.act, Between, signed, h2, h3, h6, key.2]
  exact ⟨⟨trivial, by rw [← pc, e]; exact key.1⟩, trivial, trivial⟩

theorem roundsTo_step (b : Nat) {K k : Nat} (h : k < K) : roundsTo b K k = roundsTo b K (k + 1) ++ round b k := by
  unfold roundsTo
  rw [show K - k = (K - (k + 1)) + 1 by omega, List.range'_succ, List.reverse_cons, List.flatMap_append]; simp

/-- All rounds from K − 1 down to k: the store has the digits of the quotient from place k on. -/
theorem rounds_between {b d : Nat} (hd : 0 < d) (hb : d < 2 ^ b) (K n : Nat) {M : Machine} (h : Between b n d K M) (j : Nat) :
    ∀ k, k + j = K → let M' := follow b K n d (roundsTo b K k) M
      Between b n d k M' ∧
        M'.hand.notes = (List.range' k (K - k)).reverse.foldl (fun A i => A.quotient i ((n / d).testBit i)) M.hand.notes ∧
        ∀ i, k ≤ i → i < K → M'.store i = (n / d).testBit i := by
  induction j with
  | zero => intro k e; obtain rfl : k = K := by omega
            refine ⟨by simpa [roundsTo, follow] using h, by simp [roundsTo, follow], fun i h1 h2 => by omega⟩
  | succ j ih =>
    intro k e
    obtain ⟨h1, h2, h3⟩ := ih (k + 1) (by omega)
    rw [roundsTo_step b (by omega), follow_append]
    obtain ⟨g1, g2, g3⟩ := round_between hd hb K n k h1
    refine ⟨g1, g2.trans ?_, fun i a c => ?_⟩
    · rw [h2, show K - k = (K - (k + 1)) + 1 by omega, List.range'_succ, List.reverse_cons, List.foldl_append]; rfl
    · rw [g3, put]
      split
      · next e => rw [e]
      · exact h3 i (by omega) c

/-- (iii) After the last round the sweep leaves the digits of n mod d at the places below b. -/
theorem remainders_digits {b d : Nat} (hd : 0 < d) (hb : d < 2 ^ b) (K n : Nat) {M : Machine} (h : Between b n d 0 M) :
    let M' := follow b K n d (remainders b) M
    (∀ i, i < b → M'.buffer i = (n % d).testBit i) ∧
      M'.hand.notes = (List.range b).foldl (fun A i => A.remainder i ((n % d).testBit i)) M.hand.notes := by
  obtain ⟨_, _, h3, h4, h5⟩ := remainders_follow b K n d M b
  simp only [remainders]
  generalize follow b K n d ((List.range b).map .remainder) M = S at h3 h4 h5
  have hs := h.2
  rw [signed, ← h.1, Nat.pow_zero, Nat.div_one] at hs
  have hr : n % d < d := Nat.mod_lt _ hd
  have b0 : b ≠ 0 := by rintro rfl; omega
  have pc : ((2 ^ b : Nat) : Int) = 2 ^ b := by simp
  rw [← pc] at hs
  have v : value S.buffer b = n % d := by
    have l := value_lt S.buffer b
    cases hM : M.hand.sign
    · rw [h4 hM]; simp [hM] at hs; omega
    · have := h5 hM
      rw [ite_eq_right b0, value_testBit, Nat.mod_eq_of_lt hb] at this
      cases hC : S.hand.carry <;> simp [hM, hC] at hs this <;> omega
  have dig : ∀ i, i < b → S.buffer i = (n % d).testBit i := fun i hi => by rw [← v, testBit_value _ hi]
  exact ⟨dig, h3.trans (foldl_congr (fun A i hi => by rw [dig i (List.mem_range.1 hi)]) _)⟩

/-! ### What is noted -/

theorem quotient_noted (q K : Nat) (A : Notes) (h : A.widthQ ≠ 0) :
    (List.range K).reverse.foldl (fun A i => A.quotient i (q.testBit i)) A = A := by
  induction K with
  | zero => rfl
  | succ K ih => rw [List.range_succ, List.reverse_append]; simp only [List.reverse_singleton, List.singleton_append, List.foldl_cons]
                 rw [show A.quotient K (q.testBit K) = A by simp [Notes.quotient, h]]; exact ih

/-- Going down: the first digit 1, or place 0, gives the width of the quotient. -/
theorem quotient_width {q K : Nat} (hK : 1 ≤ K) (hq : q < 2 ^ K) (A : Notes) (h : A.widthQ = 0) :
    (List.range K).reverse.foldl (fun A i => A.quotient i (q.testBit i)) A = { A with widthQ := bits q } := by
  induction K with
  | zero => omega
  | succ K ih =>
    rw [List.range_succ, List.reverse_append]; simp only [List.reverse_singleton, List.singleton_append, List.foldl_cons]
    by_cases t : q.testBit K = true ∨ K = 0
    · have w : bits q = K + 1 := by
        rcases t with t | rfl
        · exact bits_eq (Nat.ge_two_pow_of_testBit t) hq
        · have := (lt_two_pow_iff_bits_le (Nat.le_refl 1)).1 hq; have := bits_pos q; omega
      rw [show A.quotient K (q.testBit K) = { A with widthQ := K + 1 } by simp only [Notes.quotient, h, true_and]; rw [ite_eq_left t],
        quotient_noted _ _ _ (Nat.succ_ne_zero K), w]
    · rw [show A.quotient K (q.testBit K) = A by simp only [Notes.quotient, h, true_and]; rw [ite_eq_right t]]
      refine ih (by omega) (Nat.lt_of_not_le fun g => t (.inl ?_))
      rw [Nat.testBit_eq_decide_div_mod_eq, Nat.div_eq_of_lt_le (k := 1) (by omega) (by rw [Nat.pow_succ] at hq; omega)]; rfl

/-- Going up: the last digit 1, or place 0, gives the width of the remainder. -/
theorem remainder_width {r b : Nat} (hb : 1 ≤ b) (hr : r < 2 ^ b) (A : Notes) :
    (List.range b).foldl (fun A i => A.remainder i (r.testBit i)) A = { A with widthR := bits r } := by
  have up : ∀ m, 1 ≤ m → (List.range m).foldl (fun A i => A.remainder i (r.testBit i)) A = { A with widthR := bits (r % 2 ^ m) } := by
    intro m
    induction m with
    | zero => omega
    | succ m ih =>
      intro _
      rw [List.range_succ, List.foldl_append]
      have l := Nat.mod_lt r (Nat.two_pow_pos m)
      have e : r % 2 ^ (m + 1) = r % 2 ^ m + 2 ^ m * (r.testBit m).toNat := by rw [Nat.mod_pow_succ, Nat.toNat_testBit]
      by_cases m0 : m = 0
      · subst m0
        have : bits (r % 2 ^ 1) = 1 := by
          have := (lt_two_pow_iff_bits_le (Nat.le_refl 1)).1 (Nat.mod_lt r (Nat.two_pow_pos 1)); have := bits_pos (r % 2 ^ 1); omega
        simp [Notes.remainder, this]
      · rw [ih (by omega), List.foldl_cons, List.foldl_nil, e]
        cases r.testBit m
        · simp [Notes.remainder, m0]
        · rw [bits_eq (n := r % 2 ^ m + 2 ^ m * true.toNat) (k := m) (by simp) (by rw [Nat.pow_succ]; simp; omega)]
          simp [Notes.remainder]
  rw [up b hb, Nat.mod_eq_of_lt hr]

/-- The emission: a cell for each place of the quotient below its width, going down. -/
theorem quotient_formed (q K : Nat) (A : Notes) (h : A.widthQ ≤ K) :
    (List.range K).reverse.foldl (fun A i => A.copyQ i (q.testBit i)) A =
      { A with cells := A.cells ++ (List.range A.widthQ).reverse.map fun i => .quotient i (q.testBit i) } := by
  have down : ∀ (m : Nat) (A : Notes), (List.range m).reverse.foldl (fun A i => A.copyQ i (q.testBit i)) A =
      { A with cells := A.cells ++ (List.range (min m A.widthQ)).reverse.map fun i => .quotient i (q.testBit i) } := by
    intro m
    induction m with
    | zero => intro A; simp
    | succ m ih =>
      intro A
      rw [List.range_succ, List.reverse_append]; simp only [List.reverse_singleton, List.singleton_append, List.foldl_cons]
      rw [ih]
      simp only [Notes.copyQ]
      split
      · next l => rw [show min (m + 1) A.widthQ = m + 1 by omega, List.range_succ, List.reverse_append]
                  simp [show min m A.widthQ = m by omega]
      · next l => rw [show min (m + 1) A.widthQ = min m A.widthQ by omega]
  rw [down K, Nat.min_eq_right h]

/-- The emission: a cell for each place of the remainder below its width, going down. -/
theorem remainder_formed (r b : Nat) (A : Notes) (h : A.widthR ≤ b) :
    (List.range b).reverse.foldl (fun A i => A.copyR i (r.testBit i)) A =
      { A with cells := A.cells ++ (List.range A.widthR).reverse.map fun i => .remainder i (r.testBit i) } := by
  have down : ∀ (m : Nat) (A : Notes), (List.range m).reverse.foldl (fun A i => A.copyR i (r.testBit i)) A =
      { A with cells := A.cells ++ (List.range (min m A.widthR)).reverse.map fun i => .remainder i (r.testBit i) } := by
    intro m
    induction m with
    | zero => intro A; simp
    | succ m ih =>
      intro A
      rw [List.range_succ, List.reverse_append]; simp only [List.reverse_singleton, List.singleton_append, List.foldl_cons]
      rw [ih]
      simp only [Notes.copyR]
      split
      · next l => rw [show min (m + 1) A.widthR = m + 1 by omega, List.range_succ, List.reverse_append]
                  simp [show min m A.widthR = m by omega]
      · next l => rw [show min (m + 1) A.widthR = min m A.widthR by omega]
  rw [down b, Nat.min_eq_right h]

/-! ### The whole division -/

/-- The digits of a number, as cells of the quotient or of the remainder, from the top. -/
def quotientCells (q : Nat) : List Cell := (List.range (bits q)).reverse.map fun i => .quotient i (q.testBit i)
@[inherit_doc quotientCells] def remainderCells (r : Nat) : List Cell := (List.range (bits r)).reverse.map fun i => .remainder i (r.testBit i)

/-- The numbers that a list of cells forms, each digit at its place. -/
def numberQ (l : List Cell) : Nat := (l.map fun | .quotient i x => 2 ^ i * x.toNat | _ => 0).sum
@[inherit_doc numberQ] def numberR (l : List Cell) : Nat := (l.map fun | .remainder i x => 2 ^ i * x.toNat | _ => 0).sum

theorem formed_numbers (q r : Nat) (l : List Cell) (h : l = quotientCells q ++ remainderCells r ++ [.head, .slot false, .slot true]) :
    numberQ l = q ∧ numberR l = r ∧ l.length = 3 + bits q + bits r := by
  have zero : ∀ l : List Nat, (l.map fun _ => 0).sum = 0 := fun l => by induction l <;> simp_all
  subst h
  refine ⟨?_, ?_, by simp [quotientCells, remainderCells]; omega⟩
  · have := fromPlaces_bits q
    simp only [fromPlaces] at this
    simp only [numberQ, quotientCells, remainderCells, List.map_append, List.sum_append, List.map_map, List.map_cons, List.map_nil]
    rw [show ((fun | .quotient i x => 2 ^ i * x.toNat | _ => 0 : Cell → Nat) ∘ fun i => Cell.remainder i (r.testBit i)) = fun _ => 0 from rfl,
      show ((fun | .quotient i x => 2 ^ i * x.toNat | _ => 0 : Cell → Nat) ∘ fun i => Cell.quotient i (q.testBit i)) =
        fun i => 2 ^ i * (q.testBit i).toNat from rfl, zero, List.map_reverse, List.sum_reverse, this]; rfl
  · have := fromPlaces_bits r
    simp only [fromPlaces] at this
    simp only [numberR, quotientCells, remainderCells, List.map_append, List.sum_append, List.map_map, List.map_cons, List.map_nil]
    rw [show ((fun | .remainder i x => 2 ^ i * x.toNat | _ => 0 : Cell → Nat) ∘ fun i => Cell.remainder i (r.testBit i)) =
        fun i => 2 ^ i * (r.testBit i).toNat from rfl,
      show ((fun | .remainder i x => 2 ^ i * x.toNat | _ => 0 : Cell → Nat) ∘ fun i => Cell.quotient i (q.testBit i)) = fun _ => 0 from rfl,
      zero, List.map_reverse, List.sum_reverse, this]
    simp

/-- What the two widths say about the two numbers, in the form that the sweeps need. -/
theorem widths {n d : Nat} (hd : 0 < d) (h : bits d ≤ bits n) :
    1 ≤ bits d ∧ 2 ^ (bits d - 1) ≤ d ∧ d < 2 ^ bits d ∧ n < 2 ^ (bits d - 1 + (bits n - bits d + 1)) ∧
      n / d < 2 ^ (bits n - bits d + 1) ∧ n % d < 2 ^ bits d := by
  have pd := bits_pos d
  have w := div_width (Nat.pos_iff_ne_zero.1 hd) h
  refine ⟨pd, two_pow_le (Nat.pos_iff_ne_zero.1 hd), lt_two_pow_bits d, ?_, (lt_two_pow_iff_bits_le (by omega)).2 w.1,
    (lt_two_pow_iff_bits_le pd).2 w.2⟩
  rw [show bits d - 1 + (bits n - bits d + 1) = bits n by omega]; exact lt_two_pow_bits n

/-- THEOREM (the size pass finds the digits and keeps them). Whatever the machine holds when it begins, it leaves the digits of ⌊n/d⌋ at the K
places of the store and those of n mod d at the places below b of the buffer. It has noted both widths and formed no cell. -/
theorem size_pass_keeps {n d : Nat} (hd : 0 < d) (h : bits d ≤ bits n) (M : Machine) (hq : M.hand.notes.widthQ = 0) :
    let b := bits d
    let K := bits n - b + 1
    let M' := follow b K n d (sizeSteps b K) M
    (∀ k, k < K → M'.store k = (n / d).testBit k) ∧ (∀ i, i < b → M'.buffer i = (n % d).testBit i) ∧
      M'.hand.notes = ⟨bits (n / d), bits (n % d), M.hand.notes.cells⟩ := by
  intro b K
  obtain ⟨w1, w2, w3, w4, w5, w6⟩ := widths hd h
  obtain ⟨l1, l2⟩ := loads_between w1 w2 w4 M
  obtain ⟨r1, r2, r3⟩ := rounds_between hd w3 K n l1 K 0 (Nat.zero_add K)
  obtain ⟨m1, m2⟩ := remainders_digits hd w3 K n r1
  simp only [sizeSteps, follow_append]
  refine ⟨fun k hk => ?_, m1, ?_⟩
  · rw [follow_store b K n d (remainders b) (by simp [remainders, Action.spot])]; exact r3 k (Nat.zero_le k) hk
  · rw [m2, r2, l2, Nat.sub_zero, ← List.range_eq_range', quotient_width (by omega) w5 _ hq, remainder_width w1 w6]

/-- A list of copies changes neither buffer nor store, and forms cells from the digits that stand there. -/
theorem copies_follow (b K n d : Nat) (l : List Nat) (M : Machine) :
    follow b K n d (l.map .copyQ) M =
        ⟨M.buffer, M.store, { M.hand with notes := l.foldl (fun A k => A.copyQ k (M.store k)) M.hand.notes }⟩ ∧
      follow b K n d (l.map .copyR) M =
        ⟨M.buffer, M.store, { M.hand with notes := l.foldl (fun A i => A.copyR i (M.buffer i)) M.hand.notes }⟩ := by
  have same : ∀ (β : Nat → Bool) (i : Nat), put β i (β i) = β := fun β i => funext fun j => by
    unfold put; split
    · next e => rw [e]
    · rfl
  induction l generalizing M with
  | nil => exact ⟨rfl, rfl⟩
  | cons i l ih =>
    constructor
    · refine ((ih (step b K n d M (.copyQ i))).1).trans ?_
      simp only [step, Action.spot, Action.act, same, List.foldl_cons]
    · refine ((ih (step b K n d M (.copyR i))).2).trans ?_
      simp only [step, Action.spot, Action.act, same, List.foldl_cons]

/-- THEOREM (the emission only copies). None of its steps reads a digit of n or d, whatever the sign, and it leaves buffer and store as they are. The cells that it
forms are the digits kept in the store below the noted width of the quotient, those kept in the buffer below that of the remainder, and the pair. -/
theorem emission_copies (b K n d : Nat) (M : Machine) :
    let M' := follow b K n d (emissionSteps b K) M
    (∀ t ∈ emissionSteps b K, t.readsN b K = none ∧ ∀ sign, t.readsD b sign = none) ∧ M'.buffer = M.buffer ∧ M'.store = M.store ∧
      M'.hand.notes = ((((List.range b).reverse.foldl (fun A i => A.copyR i (M.buffer i))
        ((List.range K).reverse.foldl (fun A k => A.copyQ k (M.store k)) M.hand.notes)).form .head).form (.slot false)).form (.slot true) := by
  simp only [emissionSteps, follow_append, (copies_follow ..).1, (copies_follow ..).2]
  refine ⟨?_, rfl, rfl, rfl⟩
  intro t ht
  simp only [List.mem_append, List.mem_map, List.mem_cons, List.not_mem_nil, or_false] at ht
  rcases ht with (⟨i, _, rfl⟩ | ⟨i, _, rfl⟩) | rfl | rfl | rfl <;> exact ⟨rfl, fun _ => rfl⟩

/-- THEOREM (b + 1 places of the buffer are enough). After the load and after each round, the signed value of the buffer is from −d to
below d, whatever the machine held before. Here k is the number of rounds that are still to come. -/
theorem buffer_enough {n d : Nat} (hd : 0 < d) (h : bits d ≤ bits n) (M : Machine) (k : Nat) (hk : k ≤ bits n - bits d + 1) :
    let K := bits n - bits d + 1
    let s := signed (bits d) (follow (bits d) K n d (loads (bits d) ++ roundsTo (bits d) K k) M).buffer
    s < d ∧ -(d : Int) ≤ s := by
  intro K
  obtain ⟨w1, w2, w3, w4, _, _⟩ := widths hd h
  obtain ⟨l1, _⟩ := loads_between w1 w2 w4 M
  have := (rounds_between hd w3 K n l1 (K - k) k (by omega)).1
  rw [follow_append]; exact (this.inside hd).symm

/-- The machine at the start: nothing is noted, and the rest of what it holds is arbitrary. -/
def fresh (buffer store : Nat → Bool) (sign carry kept : Bool) : Machine := ⟨buffer, store, ⟨sign, carry, kept, ⟨0, 0, []⟩⟩⟩

/-- THEOREM (the division is right, step by step, and its price is the number of its steps). Let d > 0 have no more digits than n, let a and
b be their widths, B = b + 1, K = a − b + 1, R = a + 4 and T = B + K + 8p. The list `schedule a b` depends on a and b alone. Whatever the
machine holds at the start, carrying out the list notes the widths of ⌊n/d⌋ and of n mod d and forms these cells: the digits of ⌊n/d⌋ and
those of n mod d, each from the leading place down, the head and the two slots of the pair. They are as many as the construction that is
paid. The list has B + K(B + 1) + b + R entries, and the work is a + b + R + T and these. -/
theorem division_steps {n d : Nat} (hd : 0 < d) (h : bits d ≤ bits n) (buffer store : Nat → Bool) (sign carry kept : Bool) :
    let a := bits n
    let b := bits d
    let l := schedule a b
    let N := (follow b (a - b + 1) n d l (fresh buffer store sign carry kept)).hand.notes
    N.widthQ = bits (n / d) ∧ N.widthR = bits (n % d) ∧
    N.cells = quotientCells (n / d) ++ remainderCells (n % d) ++ [.head, .slot false, .slot true] ∧
    numberQ N.cells = n / d ∧ numberR N.cells = n % d ∧ N.cells.length = (divmodQuote n d).cons ∧
    l.length = (b + 1) + (a - b + 1) * ((b + 1) + 1) + b + (a + 4) ∧
    (divmodQuote n d).work = a + b + (a + 4) + ((b + 1) + (a - b + 1) + 8 * pw a b) + l.length := by
  intro a b l N
  obtain ⟨w1, _, _, _, w5, w6⟩ := widths hd h
  have hN : N = ⟨bits (n / d), bits (n % d), quotientCells (n / d) ++ remainderCells (n % d) ++ [.head, .slot false, .slot true]⟩ := by
    obtain ⟨k1, k2, k3⟩ := size_pass_keeps hd h (fresh buffer store sign carry kept) rfl
    simp only [N, l, schedule, follow_append, a, b]
    rw [(emission_copies ..).2.2.2, k3,
      foldl_congr (l := (List.range (bits n - bits d + 1)).reverse) (g := fun A i => A.copyQ i ((n / d).testBit i))
        (fun A i hi => by rw [k1 i (List.mem_range.1 (List.mem_reverse.1 hi))]),
      quotient_formed _ _ _ ((lt_two_pow_iff_bits_le (by omega)).1 w5),
      foldl_congr (l := (List.range (bits d)).reverse) (g := fun A i => A.copyR i ((n % d).testBit i))
        (fun A i hi => by rw [k2 i (List.mem_range.1 (List.mem_reverse.1 hi))]),
      remainder_formed _ _ _ ((lt_two_pow_iff_bits_le w1).1 w6)]
    simp [Notes.form, fresh, quotientCells, remainderCells]
  obtain ⟨f1, f2, f3⟩ := formed_numbers _ _ _ (congrArg Notes.cells hN)
  have d0 : d ≠ 0 := Nat.pos_iff_ne_zero.1 hd
  refine ⟨congrArg Notes.widthQ hN, congrArg Notes.widthR hN, congrArg Notes.cells hN, f1, f2, ?_, schedule_length h, ?_⟩
  · rw [f3, divmod_cons, ite_eq_right d0]
  · rw [schedule_length h]
    simp only [divmodQuote, d0, show ¬ bits n < bits d by omega, ite_false, a, b]

/-! ### The digits of the operands that are read -/

/-- The places of n that a list of actions reads, in their order. -/
def placesN (b K : Nat) (l : List Action) : List Nat := l.filterMap (·.readsN b K)

/-- The places of d that a list of actions reads if the sign is `sign` in each of them. -/
def placesD (b : Nat) (sign : Bool) (l : List Action) : List Nat := l.filterMap (·.readsD b sign)

/-- THEOREM (the digits read). The size pass reads each digit of n once, from place a − 1 down to 0. A round reads each digit of d once, from 0 up to
b − 1, and so does the last sweep if the sign is 1; if it is 0 the sweep reads nothing, and the load never reads d. These are the two ranges of the page's table. The emission reads nothing, so it has none.
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "| load and shift together | dividend | a−1 down to 0 | once |"
SOURCE compiler/m2/editions/E4/DIVISION-PRICE.md: "| shift and subtract or add; remainder | divisor | 0 up to b−1 | K times, and once more if the sign is 1 at the end |" -/
theorem schedule_reads {n d : Nat} (hd : 0 < d) (h : bits d ≤ bits n) (sign : Bool) (k : Nat) :
    let a := bits n
    let b := bits d
    let K := a - b + 1
    placesN b K (sizeSteps b K) = (List.range a).reverse ∧
    placesD b sign (loads b) = [] ∧ placesD b sign (round b k) = List.range b ∧
    placesD b sign (remainders b) = (if sign then List.range b else []) ∧
    placesN b K (emissionSteps b K) = [] ∧ placesD b sign (emissionSteps b K) = [] ∧
    digits .divmod n d = ⟨some [⟨false, a - 1, 0, .dividend⟩, ⟨true, 0, b - 1, .divisor⟩], some []⟩ := by
  intro a b K
  have hb : 1 ≤ b := bits_pos d
  have hK : b - 1 + K = a := by simp only [K]; omega
  have none_of : ∀ {α : Type} (f : Nat → α) (g : α → Option Nat) (l : List Nat), (∀ i ∈ l, g (f i) = none) → (l.map f).filterMap g = [] :=
    fun f g l hl => by rw [List.filterMap_map, List.filterMap_eq_nil_iff]; exact hl
  have all_of : ∀ {α : Type} (f : Nat → α) (g : α → Option Nat) (l : List Nat), (∀ i ∈ l, g (f i) = some i) → (l.map f).filterMap g = l :=
    fun f g l => by
      induction l with
      | nil => intro _; rfl
      | cons i l ih => intro hl
                       rw [List.map_cons, List.filterMap_cons_some (hl i (List.mem_cons_self ..)), ih fun j hj => hl j (List.mem_cons_of_mem _ hj)]
  -- the load reads the places from a − 1 down to K
  have low : ∀ m, m + 1 ≤ b → (((List.range m).reverse.map Action.load).filterMap (·.readsN b K)) = (List.range' K m).reverse := by
    intro m
    induction m with
    | zero => intro _; rfl
    | succ m ih => intro hm
                   rw [List.range_succ, List.reverse_append, List.range'_concat, List.reverse_append]
                   simp only [List.reverse_singleton, List.singleton_append, List.map_cons]
                   rw [List.filterMap_cons_some (b := m + K) (by simp only [Action.readsN]; rw [ite_eq_left (by omega)]), ih (by omega)]
                   simp [Nat.add_comm]
  have load : (loads b).filterMap (·.readsN b K) = (List.range' K (b - 1)).reverse := by
    rw [loads, show b + 1 = (b - 1) + 1 + 1 by omega, List.range_succ, List.range_succ, List.append_assoc, List.reverse_append, List.map_append,
      List.filterMap_append, low _ (by omega), none_of, List.nil_append]
    intro i hi
    simp only [List.singleton_append, List.reverse_cons, List.reverse_nil, List.nil_append, List.mem_cons, List.not_mem_nil, or_false] at hi
    simp only [Action.readsN]; rw [ite_eq_right (by omega)]
  -- each round reads its one digit
  have one : ∀ k, (round b k).filterMap (·.readsN b K) = [k] := by
    intro k
    rw [round, List.filterMap_append, List.range_succ_eq_map, List.map_cons, List.filterMap_cons_some (b := k) (by simp [Action.readsN]), List.map_map, none_of]
    · rfl
    · intro i _; simp [Action.readsN]
  have all : ∀ l : List Nat, (l.flatMap (round b)).filterMap (·.readsN b K) = l := by
    intro l
    induction l with
    | nil => rfl
    | cons k l ih => rw [List.flatMap_cons, List.filterMap_append, one, ih]; rfl
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · rw [placesN, sizeSteps, List.filterMap_append, List.filterMap_append, load, roundsTo, all, remainders, none_of _ _ _ (fun _ _ => rfl),
      List.append_nil, Nat.sub_zero, ← List.reverse_append, ← hK, List.range_eq_range', Nat.add_comm (b - 1)]
    have := List.range'_append_1 (s := 0) (m := K) (n := b - 1)
    rw [Nat.zero_add] at this; rw [this]
  · exact none_of _ _ _ fun _ _ => rfl
  · rw [placesD, round, List.range_succ, List.map_append, List.append_assoc, List.filterMap_append, all_of]
    · simp [Action.readsD]
    · intro i hi; simp only [Action.readsD]; rw [ite_eq_left (List.mem_range.1 hi)]
  · cases sign
    · exact none_of _ _ _ fun _ _ => rfl
    · exact all_of _ _ _ fun _ _ => rfl
  · exact List.filterMap_eq_nil_iff.2 fun t ht => ((emission_copies b K n d (fresh (fun _ => false) (fun _ => false) false false false)).1 t ht).1
  · exact List.filterMap_eq_nil_iff.2 fun t ht => ((emission_copies b K n d (fresh (fun _ => false) (fun _ => false) false false false)).1 t ht).2 sign
  · simp only [digits, divisionDigits, Nat.pos_iff_ne_zero.1 hd, show ¬ bits n < bits d by omega, ite_false, a, b]

end LoomE4.LongDivision
