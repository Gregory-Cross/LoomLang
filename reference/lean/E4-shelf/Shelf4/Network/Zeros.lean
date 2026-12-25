import Init
/-
Comparator networks on lists of naturals, without Loom. A network that sorts all lists of zeros and ones sorts all lists (`zeroOne`).
And the same network works on 2^n inputs at once, if wire i holds a number whose digit j is the value of wire i in input j.
-/
namespace LoomE4.Network

/-- A comparator (i, j): the smaller value goes to wire i, the larger to wire j. -/
abbrev Cmp := Nat × Nat

/-- All comparators are (i, j) with i < j < n. -/
def valid (n : Nat) (net : List Cmp) : Prop :=
  ∀ c ∈ net, c.1 < c.2 ∧ c.2 < n

/-- The value at place i, and 0 beyond the end. -/
def read (xs : List Nat) (i : Nat) : Nat := xs.getD i 0

/-- One comparator; both values are read first. -/
def step (c : Cmp) (xs : List Nat) : List Nat :=
  (xs.set c.1 (min (read xs c.1) (read xs c.2))).set c.2 (max (read xs c.1) (read xs c.2))

/-- The comparators in their order. -/
def run : List Cmp → List Nat → List Nat
  | [], xs => xs
  | c::cs, xs => run cs (step c xs)

/-- One comparator on columns: `and` is the smaller of two digits, `or` the larger. -/
def stepPacked (c : Cmp) (xs : List Nat) : List Nat :=
  (xs.set c.1 (read xs c.1 &&& read xs c.2)).set c.2 (read xs c.1 ||| read xs c.2)

/-- All comparators on columns. -/
def runPacked : List Cmp → List Nat → List Nat
  | [], xs => xs
  | c::cs, xs => runPacked cs (stepPacked c xs)

/-- No value is larger than the next one. -/
def SortedN (xs : List Nat) : Prop :=
  ∀ i, i+1 < xs.length → read xs i ≤ read xs (i+1)

/-- Only zeros and ones. -/
def binary (xs : List Nat) : Prop := ∀ x ∈ xs, x ≤ 1

/-- The network puts every list of n naturals in order. -/
def sorts (n : Nat) (net : List Cmp) : Prop :=
  ∀ xs : List Nat, xs.length = n → SortedN (run net xs)

@[simp] theorem length_step (c : Cmp) (xs : List Nat) : (step c xs).length = xs.length := by simp [step]
@[simp] theorem length_stepPacked (c : Cmp) (xs : List Nat) : (stepPacked c xs).length = xs.length := by simp [stepPacked]
@[simp] theorem length_run (cs : List Cmp) (xs : List Nat) : (run cs xs).length = xs.length := by
  induction cs generalizing xs <;> simp [run, *]
@[simp] theorem length_runPacked (cs : List Cmp) (xs : List Nat) : (runPacked cs xs).length = xs.length := by
  induction cs generalizing xs <;> simp [runPacked, *]

theorem read_map (f : Nat → Nat) (hf : f 0 = 0) (xs : List Nat) (i : Nat) :
    read (xs.map f) i = f (read xs i) := by
  simp only [read, List.getD_eq_getElem?_getD, List.getElem?_map]
  cases xs[i]? <;> simp [hf]

/-- 1 for the numbers above t. -/
def threshold (t x : Nat) : Nat := if x ≤ t then 0 else 1
@[simp] theorem threshold_zero (t : Nat) : threshold t 0 = 0 := by simp [threshold]
theorem threshold_le_one (t x : Nat) : threshold t x ≤ 1 := by unfold threshold; split <;> omega
theorem threshold_mono (t : Nat) {x y : Nat} (h : x ≤ y) :
  threshold t x ≤ threshold t y := by unfold threshold; split <;> split <;> omega

theorem threshold_min (t x y : Nat) : threshold t (min x y) = min (threshold t x) (threshold t y) := by
  by_cases h : x ≤ y
  · rw [Nat.min_eq_left h, Nat.min_eq_left (threshold_mono t h)]
  · have h' : y ≤ x := by omega
    rw [Nat.min_eq_right h', Nat.min_eq_right (threshold_mono t h')]

theorem threshold_max (t x y : Nat) : threshold t (max x y) = max (threshold t x) (threshold t y) := by
  by_cases h : x ≤ y
  · rw [Nat.max_eq_right h, Nat.max_eq_right (threshold_mono t h)]
  · have h' : y ≤ x := by omega
    rw [Nat.max_eq_left h', Nat.max_eq_left (threshold_mono t h')]

theorem threshold_step (t : Nat) (c : Cmp) (xs : List Nat) :
    (step c xs).map (threshold t) = step c (xs.map (threshold t)) := by
  simp [step, read_map, threshold_min, threshold_max]

theorem threshold_run (t : Nat) (cs : List Cmp) (xs : List Nat) :
    (run cs xs).map (threshold t) = run cs (xs.map (threshold t)) := by
  induction cs generalizing xs with
  | nil => rfl
  | cons c cs ih => simp only [run, ih, threshold_step]

theorem binary_threshold (t : Nat) (xs : List Nat) : binary (xs.map (threshold t)) := by
  intro x hx
  obtain ⟨a, ha, rfl⟩ := List.mem_map.mp hx
  exact threshold_le_one t a

/-- Zeros and ones are enough. If two neighbours come out as u > v, take the threshold v: that input of zeros and ones comes out as 1, 0. -/
theorem zeroOne (n : Nat) (cs : List Cmp) :
  sorts n cs ↔ ∀ xs : List Nat, xs.length = n → binary xs → SortedN (run cs xs) := by
  constructor
  · intro h xs hx _; exact h xs hx
  · intro h xs hx i hi
    let ys := run cs xs
    let t := read ys (i+1)
    by_cases hn : read ys i ≤ t
    · exact hn
    · exfalso
      have hlt : t < read ys i := Nat.lt_of_not_ge hn
      have hb := h (xs.map (threshold t)) (by simpa using hx) (binary_threshold t xs)
      rw [←threshold_run] at hb
      have hh := hb i (by simpa using hi)
      rw [read_map _ (threshold_zero t), read_map _ (threshold_zero t)] at hh
      change threshold t (read ys i) ≤ threshold t t at hh
      unfold threshold at hh
      simp [hn] at hh

/-- Digit j of x. -/
def bit (j x : Nat) : Nat := if x.testBit j then 1 else 0
@[simp] theorem bit_zero (j : Nat) : bit j 0 = 0 := by simp [bit]
theorem bit_and (j x y : Nat) : bit j (x &&& y) = min (bit j x) (bit j y) := by
  simp only [bit, Nat.testBit_and]
  cases x.testBit j <;> cases y.testBit j <;> decide

theorem bit_or (j x y : Nat) : bit j (x ||| y) = max (bit j x) (bit j y) := by
  simp only [bit, Nat.testBit_or]
  cases x.testBit j <;> cases y.testBit j <;> decide

/-- Input j out of the columns. -/
def bitAt (j : Nat) (columns : List Nat) : List Nat := columns.map (bit j)

theorem packed_step_bit (j : Nat) (c : Cmp) (columns : List Nat) :
    bitAt j (stepPacked c columns) = step c (bitAt j columns) := by
  simp [bitAt, stepPacked, step, read_map, bit_and, bit_or]

/-- Digit by digit the packed run is the plain one. -/
theorem packed_run_bit (j : Nat) (cs : List Cmp) (columns : List Nat) :
    bitAt j (runPacked cs columns) = run cs (bitAt j columns) := by
  induction cs generalizing columns with
  | nil => rfl
  | cons c cs ih => simp only [runPacked, run, ih, packed_step_bit]

/-- Input j: wire i has digit i of j. -/
def inputBits (n j : Nat) : List Nat := (List.range n).map (fun i => bit i j)

/-- The columns hold all 2^n inputs. -/
def initial (n : Nat) (columns : List Nat) : Prop :=
  columns.length = n ∧ ∀ j, j < 2^n → bitAt j columns = inputBits n j

/-- The number of an input. -/
def encode : List Nat → Nat
  | [] => 0
  | x::xs => x + 2 * encode xs

theorem encode_lt (xs : List Nat) (h : binary xs) : encode xs < 2^xs.length := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    have hx := h x (List.mem_cons_self ..)
    have ht : binary xs := fun a ha => h a (List.mem_cons_of_mem _ ha)
    have h' := ih ht
    simp only [encode, List.length_cons, Nat.pow_succ]
    omega

theorem inputBits_succ (n j : Nat) :
    inputBits (n+1) j = bit 0 j :: inputBits n (j/2) := by
  simp only [inputBits, List.range_succ_eq_map, List.map_cons, List.map_map]
  congr 1
  apply List.map_congr_left
  intro i hi
  simp [bit, Nat.testBit_succ]

/-- Every list of zeros and ones is one of the inputs. -/
theorem inputBits_encode (xs : List Nat) (h : binary xs) :
    inputBits xs.length (encode xs) = xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    have hx := h x (List.mem_cons_self ..)
    have ht : binary xs := fun a ha => h a (List.mem_cons_of_mem _ ha)
    simp only [List.length_cons, inputBits_succ, encode]
    have hd : (x + 2 * encode xs)/2 = encode xs := by omega
    have hh : bit 0 (x + 2 * encode xs) = x := by
      simp only [bit, Nat.testBit_zero]
      have hm : (x + 2 * encode xs) % 2 = x := by omega
      rw [hm]
      by_cases hz : x = 0
      · simp [hz]
      · have ho : x = 1 := by omega
        simp [ho]
    rw [hd, hh, ih ht]

theorem length_inputBits (n j : Nat) : (inputBits n j).length = n := by simp [inputBits]
theorem binary_inputBits (n j : Nat) : binary (inputBits n j) := by
  intro x hx
  obtain ⟨a, ha, rfl⟩ := List.mem_map.mp hx
  unfold bit
  split <;> omega

theorem binary_exhaust (n : Nat) (cs : List Cmp) (columns : List Nat) (hinit : initial n columns) :
    sorts n cs ↔ ∀ j, j < 2^n → SortedN (bitAt j (runPacked cs columns)) := by
  constructor
  · intro h j hj
    rw [packed_run_bit, hinit.2 j hj]
    exact h _ (length_inputBits n j)
  · intro h
    apply (zeroOne n cs).2
    intro xs hx hb
    have he := encode_lt xs hb
    rw [hx] at he
    have hh := h (encode xs) he
    rw [packed_run_bit, hinit.2 _ he, ←hx, inputBits_encode _ hb] at hh
    exact hh

/-- A digit j where the packed run is out of order names an input that the network leaves unsorted. -/
theorem packed_counterexample (n : Nat) (cs : List Cmp) (columns : List Nat) (hinit : initial n columns)
    (j : Nat) (hj : j < 2^n) (hbad : ¬ SortedN (bitAt j (runPacked cs columns))) :
    (inputBits n j).length = n ∧ binary (inputBits n j) ∧ ¬ SortedN (run cs (inputBits n j)) := by
  rw [packed_run_bit, hinit.2 j hj] at hbad
  exact ⟨length_inputBits n j, binary_inputBits n j, hbad⟩

/-- 1 exactly where a has 1 and b has 0. -/
def badMask (a b : Nat) : Nat := a ^^^ (a &&& b)

theorem badMask_bit (a b j : Nat) :
    (badMask a b).testBit j = (a.testBit j && !(b.testBit j)) := by
  simp only [badMask, Nat.testBit_and, Nat.testBit_xor]
  cases a.testBit j <;> cases b.testBit j <;> decide

/-- The inputs with a wrong neighbour pair, as one number. -/
def bad : List Nat → Nat
  | [] | [_] => 0
  | a::b::xs => badMask a b ||| bad (b::xs)

@[simp] theorem read_cons_zero (a : Nat) (xs : List Nat) : read (a::xs) 0 = a := by simp [read]
@[simp] theorem read_cons_succ (a : Nat) (xs : List Nat) (i : Nat) : read (a::xs) (i+1) = read xs i := by simp [read]

theorem bad_bit (xs : List Nat) (j : Nat) :
    (bad xs).testBit j = true ↔ ∃ i, i+1 < xs.length ∧ (read xs i).testBit j = true ∧ (read xs (i+1)).testBit j = false := by
  induction xs with
  | nil => simp [bad]
  | cons a xs ih =>
    cases xs with
    | nil => simp [bad]
    | cons b xs =>
      simp only [bad, Nat.testBit_or, Bool.or_eq_true, badMask_bit, Bool.and_eq_true, ih]
      constructor
      · rintro (⟨ha, hb⟩ | ⟨i, hi, ha, hb⟩)
        · exact ⟨0, by simp, by simpa using ha, by simpa using hb⟩
        · exact ⟨i+1, by simp_all, by simpa using ha, by simpa [Nat.add_assoc] using hb⟩
      · rintro ⟨i, hi, ha, hb⟩
        cases i with
        | zero => exact Or.inl ⟨by simpa using ha, by simpa using hb⟩
        | succ i => exact Or.inr ⟨i, by simp_all, by simpa using ha, by simpa [Nat.add_assoc] using hb⟩

theorem bad_bit_not_sorted (xs : List Nat) (j : Nat) :
    (bad xs).testBit j = true ↔ ¬ SortedN (bitAt j xs) := by
  rw [bad_bit]
  constructor
  · rintro ⟨i, hi, ha, hb⟩ h
    have hh := h i (by simpa [bitAt] using hi)
    simp [bitAt, read_map _ (bit_zero j), bit, ha, hb] at hh
  · intro h
    by_cases hv : ∃ i, i+1 < xs.length ∧ (read xs i).testBit j = true ∧ (read xs (i+1)).testBit j = false
    · exact hv
    · exfalso
      apply h
      intro i hi
      simp only [bitAt, read_map _ (bit_zero j), bit]
      have hi' : i+1 < xs.length := by simpa [bitAt] using hi
      cases ha : (read xs i).testBit j <;> cases hb : (read xs (i+1)).testBit j <;> simp
      exact False.elim (hv ⟨i, hi', ha, hb⟩)

/-- No column has a digit at place m or above. -/
def bounded (m : Nat) (xs : List Nat) : Prop := ∀ i, read xs i < 2^m

theorem bounded_set (m : Nat) (xs : List Nat) (i a : Nat) (hx : bounded m xs) (ha : a < 2^m) :
    bounded m (xs.set i a) := by
  intro j
  simp only [read, List.getD_eq_getElem?_getD, List.getElem?_set]
  split
  · split
    · exact ha
    · simp; exact Nat.two_pow_pos m
  · exact hx j

theorem bounded_stepPacked (m : Nat) (c : Cmp) (xs : List Nat) (h : bounded m xs) :
    bounded m (stepPacked c xs) := by
  unfold stepPacked
  apply bounded_set m _ _ _ (bounded_set m _ _ _ h (Nat.and_lt_two_pow _ (h c.2)))
  exact Nat.or_lt_two_pow (h c.1) (h c.2)

theorem bounded_runPacked (m : Nat) (cs : List Cmp) (xs : List Nat) (h : bounded m xs) :
    bounded m (runPacked cs xs) := by
  induction cs generalizing xs with
  | nil => exact h
  | cons c cs ih => exact ih _ (bounded_stepPacked m c xs h)

theorem bad_bounded (m : Nat) (xs : List Nat) (h : bounded m xs) : bad xs < 2^m := by
  apply Nat.lt_pow_two_of_testBit
  intro j hj
  cases he : (bad xs).testBit j
  · rfl
  · obtain ⟨i, hi, ha, hb⟩ := (bad_bit xs j).1 he
    have hk : read xs i < 2^j := Nat.lt_of_lt_of_le (h i) (Nat.pow_le_pow_right (by decide) hj)
    simp [Nat.testBit_lt_two_pow hk] at ha

/-- The mask is 0 exactly if the network sorts every list of naturals. -/
theorem bad_zero_iff_sorts (n : Nat) (cs : List Cmp) (columns : List Nat)
    (hinit : initial n columns) (hb : bounded (2^n) columns) :
    bad (runPacked cs columns) = 0 ↔ sorts n cs := by
  rw [binary_exhaust n cs columns hinit]
  constructor
  · intro h j hj
    by_cases hs : SortedN (bitAt j (runPacked cs columns))
    · exact hs
    · have hh := (bad_bit_not_sorted _ j).2 hs
      simp [h] at hh
  · intro h
    by_cases hz : bad (runPacked cs columns) = 0
    · exact hz
    · let z := bad (runPacked cs columns)
      have hlt : z < 2^(2^n) := bad_bounded _ _ (bounded_runPacked _ _ _ hb)
      have hs : z.testBit z.log2 = true := Nat.testBit_log2 hz
      have hj : z.log2 < 2^n := by
        by_cases hc : z.log2 < 2^n
        · exact hc
        · have hk : z < 2^z.log2 := Nat.lt_of_lt_of_le hlt (Nat.pow_le_pow_right (by decide) (by omega))
          simp [Nat.testBit_lt_two_pow hk] at hs
      exact False.elim ((bad_bit_not_sorted _ _).1 hs (h _ hj))

/-- The program has no "and not": it takes `and` with the other digits of m ones. -/
theorem badMask_all (m a b : Nat) (ha : a < 2^m) :
    a &&& ((2^m-1) ^^^ b) = badMask a b := by
  apply Nat.eq_iff_testBit_eq.2
  intro j
  simp only [Nat.testBit_and, Nat.testBit_xor, Nat.testBit_two_pow_sub_one, badMask_bit]
  by_cases hj : j < m
  · simp [hj]
  · have h : a < 2^j := Nat.lt_of_lt_of_le ha (Nat.pow_le_pow_right (by decide) (by omega))
    simp [Nat.testBit_lt_two_pow h]

/-- `bad` as the program calculates it: a and not b, for m places. -/
def badAll (m : Nat) : List Nat → Nat
  | [] | [_] => 0
  | a::b::xs => (a &&& ((2^m-1) ^^^ b)) ||| badAll m (b::xs)

theorem badAll_eq_bad (m : Nat) (xs : List Nat) (h : bounded m xs) :
    badAll m xs = bad xs := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    cases xs with
    | nil => rfl
    | cons b xs =>
      have h' : bounded m (b::xs) := by
        intro i
        simpa using h (i+1)
      have ha : a < 2^m := by simpa using h 0
      simp [badAll, bad, badMask_all m a b ha, ih h']

theorem badAll_zero_iff_sorts (n : Nat) (cs : List Cmp) (columns : List Nat)
    (hinit : initial n columns) (hb : bounded (2^n) columns) :
    badAll (2^n) (runPacked cs columns) = 0 ↔ sorts n cs := by
  rw [badAll_eq_bad _ _ (bounded_runPacked _ _ _ hb)]
  exact bad_zero_iff_sorts n cs columns hinit hb

/-- Every digit 1 of the mask names an input that comes out unsorted. -/
theorem badAll_setbit_witness (n : Nat) (cs : List Cmp) (columns : List Nat)
    (hinit : initial n columns) (hb : bounded (2^n) columns) (j : Nat)
    (hs : (badAll (2^n) (runPacked cs columns)).testBit j = true) :
    j < 2^n ∧ (inputBits n j).length = n ∧ binary (inputBits n j) ∧ ¬ SortedN (run cs (inputBits n j)) := by
  rw [badAll_eq_bad _ _ (bounded_runPacked _ _ _ hb)] at hs
  have hlt := bad_bounded (2^n) (runPacked cs columns) (bounded_runPacked _ _ _ hb)
  have hj : j < 2^n := by
    by_cases hc : j < 2^n
    · exact hc
    · have hk : bad (runPacked cs columns) < 2^j := Nat.lt_of_lt_of_le hlt (Nat.pow_le_pow_right (by decide) (by omega))
      simp [Nat.testBit_lt_two_pow hk] at hs
  exact ⟨hj, packed_counterexample n cs columns hinit j hj ((bad_bit_not_sorted _ _).1 hs)⟩

end LoomE4.Network
