import LoomE3.Integers.Digits
import LoomE3.Integers.Division
/-
The schedule of a funded division, digit by digit, and the sweep that turns Q and s into the
quotient and the remainder of a negative dividend.

One small difference from the page, without effect on what is formed: here every pass notes t, on the
page only the first does.

The sweeps work on lists of digits (`Digits.lean`). Here n and d are the magnitudes, a = bits n,
b = bits d, K = a−b+1, and the buffer has b+1 cells. The schedule is that of E4's DIVISION-PRICE.md,
section 1 (load, shift, compare, subtract, quotient), read at SHA-256 0d8394627f30…; that page
stands in a branch, so its sentences are retold here and not quoted.
-/
namespace LoomE3.Integers
open Number

/-- What stands between two rounds. `k` is the place of the last quotient digit, K before the first
round. `lowest` is the field t, `widthQ` the width noted for Q (0: none yet).
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "In the first pass, step 4 of a round also notes the lowest place t with quotient digit 0, or K if there is none." -/
structure Rounds where
  buffer : List Bool
  quotient : List Bool
  k : Nat
  lowest : Nat
  widthQ : Nat
deriving DecidableEq, Repr

/-- The load: places b−2 to 0 get the digits a−1 to K of n, the two highest places get 0. -/
def load (a K n : Nat) : Rounds :=
  ⟨(digitsOf a n).drop K ++ [false, false], [], K, K, 0⟩

/-- One round with the next digit x of n: shift, compare, subtract unless "less", quotient digit. At
place b the divisor has the digit 0. -/
def round (d : List Bool) (x : Bool) (st : Rounds) : Rounds :=
  let shifted := (x :: st.buffer).dropLast
  let d' := d ++ [false]
  let y := compareDown shifted d' != .lt
  let k := st.k - 1
  { buffer := if y then (subtractUp shifted d' false).1 else shifted
    quotient := y :: st.quotient
    k := k
    lowest := if y then st.lowest else k
    widthQ := if st.widthQ = 0 ∧ (y = true ∨ k = 0) then k + 1 else st.widthQ }

/-- The rounds over the digits xs of n, highest place first. -/
def rounds (d : List Bool) (start : Rounds) (xs : List Bool) : Rounds := xs.foldr (round d) start

/-- What holds before and after every round. xs are the digits of n that the rounds have used, u is
what was loaded, so `val xs + 2^|xs|·u` is the number formed by the digits of n read so far. -/
structure Inv (d : List Bool) (K u : Nat) (xs : List Bool) (st : Rounds) : Prop where
  cells : st.buffer.length = d.length + 1
  below : val st.buffer < val d
  identity : val xs + 2 ^ xs.length * u = val d * val st.quotient + val st.buffer
  count : st.k + xs.length = K
  places : st.quotient.length = xs.length
  lowest : st.lowest = st.k + lowestZero st.quotient
  width : st.widthQ =
    if val st.quotient = 0 ∧ st.k ≠ 0 then 0 else st.k + bits (val st.quotient)

/-- The shift loses nothing: the highest cell holds 0 since the buffer is below d. -/
theorem shift_right {d buffer : List Bool} (x : Bool) (hl : buffer.length = d.length + 1)
    (hb : val buffer < val d) :
    val (x :: buffer).dropLast = x.toNat + 2 * val buffer ∧
      (x :: buffer).dropLast.length = d.length + 1 := by
  have ld := val_lt d
  have hx := toNat_lt_two x
  constructor
  · rw [List.dropLast_eq_take, val_take, val, List.length_cons, hl, Nat.mod_eq_of_lt]
    rw [Nat.add_sub_cancel, Nat.pow_succ]; omega
  · rw [List.length_dropLast, List.length_cons, hl]; omega

/-- **One round keeps the invariant.** -/
theorem round_inv {d xs : List Bool} {K u : Nat} {st : Rounds} (x : Bool)
    (h : Inv d K u xs st) (hk : xs.length < K) : Inv d K u (x :: xs) (round d x st) := by
  obtain ⟨cells, below, identity, count, places, lowest, width⟩ := h
  have ⟨sv, sl⟩ := shift_right x cells below
  have hx := toNat_lt_two x
  have dv : val (d ++ [false]) = val d := by rw [val_append]; simp [val]
  have dl : (d ++ [false]).length = d.length + 1 := by simp
  have eqLen := sl.trans dl.symm
  have cmp := compareDown_eq _ _ eqLen
  have sub := subtractUp_right _ _ eqLen
  have subl := length_subtractUp _ _ false eqLen
  rw [dv, sv] at cmp sub
  have hk0 : st.k ≠ 0 := by omega
  -- the identity, before the quotient digit is known
  have id2 : val (x :: xs) + 2 ^ (x :: xs).length * u
      = 2 * (val d * val st.quotient) + (x.toNat + 2 * val st.buffer) := by
    rw [val, List.length_cons, Nat.pow_succ, Nat.mul_comm (2 ^ _) 2, Nat.mul_assoc]; omega
  by_cases less : x.toNat + 2 * val st.buffer < val d
  · -- "less": the digit is 0
    have y : (compareDown (x :: st.buffer).dropLast (d ++ [false]) != .lt) = false := by
      rw [cmp, Nat.compare_eq_lt.2 less]; rfl
    have q : val (false :: st.quotient) = 2 * val st.quotient := by simp [val]
    simp only [round, y, Bool.false_eq_true, ite_false, false_or]
    refine ⟨sl, by rw [sv]; exact less, ?_, ?_, by simp [places], rfl, ?_⟩
    · rw [id2, sv, q, Nat.mul_left_comm]
    · simp only [List.length_cons]; omega
    · simp only [q, width]
      by_cases q0 : val st.quotient = 0
      · by_cases k1 : st.k - 1 = 0
        · simp [q0, hk0, k1, bits]
        · simp [q0, hk0, k1]
      · have b := bits_double (j := val st.quotient) (r := 0) (by omega) (by decide)
        rw [Nat.add_zero] at b
        have : ¬ 2 * val st.quotient = 0 := by omega
        have p : ¬ st.k + bits (val st.quotient) = 0 := by omega
        simp only [q0, this, false_and, ite_false, p, b]; omega
  · -- "equal" or "greater": subtract, the digit is 1
    have y : (compareDown (x :: st.buffer).dropLast (d ++ [false]) != .lt) = true := by
      rw [cmp]
      rcases Nat.lt_or_eq_of_le (Nat.le_of_not_lt less) with g | e
      · rw [Nat.compare_eq_gt.2 g]; rfl
      · rw [Nat.compare_eq_eq.2 e.symm]; rfl
    have q : val (true :: st.quotient) = 2 * val st.quotient + 1 := by simp [val]; omega
    have sv' := sub.2 (Nat.le_of_not_lt less)
    simp only [round, y, ite_true, true_or, and_true]
    refine ⟨subl.trans sl, by rw [sv']; omega, ?_, ?_, by simp [places], ?_, ?_⟩
    · rw [id2, sv', q, Nat.mul_add, Nat.mul_left_comm, Nat.mul_one]; omega
    · simp only [List.length_cons]; omega
    · simp only [lowest, lowestZero]; omega
    · simp only [q, width]
      by_cases q0 : val st.quotient = 0
      · simp [q0, hk0]; decide
      · have b := bits_double (j := val st.quotient) (r := 1) (by omega) (by decide)
        have : ¬ 2 * val st.quotient + 1 = 0 := by omega
        have p : ¬ st.k + bits (val st.quotient) = 0 := by omega
        simp only [q0, this, false_and, ite_false, p, b]; omega

/-- **The invariant holds after every round,** for each number of rounds up to K. -/
theorem rounds_inv {d : List Bool} {K u : Nat} {start : Rounds} (h : Inv d K u [] start)
    (xs : List Bool) (hk : xs.length ≤ K) : Inv d K u xs (rounds d start xs) := by
  induction xs with
  | nil => exact h
  | cons x xs ih =>
    exact round_inv x (ih (by simp at hk; omega)) (by simp at hk; omega)

/-! ## The whole schedule for two magnitudes -/

/-- The number of rounds, K = a−b+1. -/
def roundCount (n d : Nat) : Nat := bits n - bits d + 1

/-- Load and all K rounds. -/
def divide (n d : Nat) : Rounds :=
  rounds (digitsOf (bits d) d) (load (bits n) (roundCount n d) n)
    ((digitsOf (bits n) n).take (roundCount n d))

theorem val_divisor (d : Nat) : val (digitsOf (bits d) d) = d :=
  val_digitsOf_of_lt (lt_two_pow_bits d)

/-- The load starts the invariant: what is loaded is ⌊n/2^K⌋, and it is below d. -/
theorem load_inv {n d : Nat} (hd : 1 ≤ d) (h : bits d ≤ bits n) :
    Inv (digitsOf (bits d) d) (roundCount n d) (n / 2 ^ roundCount n d) []
      (load (bits n) (roundCount n d) n) := by
  have bd := bits_pos d
  have hn := lt_two_pow_bits n
  have ld := two_pow_le (n := d) (by omega)
  have e : bits n = roundCount n d + (bits d - 1) := by unfold roundCount; omega
  have lt : n / 2 ^ roundCount n d < 2 ^ (bits d - 1) := by
    rw [Nat.div_lt_iff_lt_mul (Nat.pow_pos (by decide)), ← Nat.pow_add, Nat.add_comm, ← e]
    exact hn
  have digits : (digitsOf (bits n) n).drop (roundCount n d)
      = digitsOf (bits d - 1) (n / 2 ^ roundCount n d) := by
    conv => lhs; rw [e]
    exact drop_digitsOf _ _ _
  have v : val (load (bits n) (roundCount n d) n).buffer = n / 2 ^ roundCount n d := by
    simp only [load, digits, val_append, val_digitsOf_of_lt lt]; simp [val]
  refine ⟨?_, ?_, ?_, rfl, rfl, rfl, ?_⟩
  · simp only [load, digits, List.length_append, length_digitsOf, List.length_cons,
      List.length_nil]; omega
  · rw [v, val_divisor]; omega
  · rw [v]; simp [val, load]
  · simp [load, val, roundCount]

/-- **The K rounds divide.** After them the quotient digits are those of ⌊n/d⌋ at K places, the
buffer holds n mod d, t is the lowest place with digit 0 (K if there is none), and the noted width
is that of ⌊n/d⌋. -/
theorem divide_right {n d : Nat} (hd : 1 ≤ d) (h : bits d ≤ bits n) :
    val (divide n d).quotient = n / d ∧ val (divide n d).buffer = n % d ∧
      (divide n d).quotient.length = roundCount n d ∧ (divide n d).buffer.length = bits d + 1 ∧
      (divide n d).k = 0 ∧ (divide n d).lowest = lowestZero (divide n d).quotient ∧
      (divide n d).widthQ = bits (n / d) := by
  have bd := bits_pos d
  have kle : roundCount n d ≤ bits n := by unfold roundCount; omega
  have len : ((digitsOf (bits n) n).take (roundCount n d)).length = roundCount n d := by
    rw [List.length_take, length_digitsOf]; omega
  have inv : Inv _ _ _ _ (divide n d) :=
    rounds_inv (load_inv hd h) ((digitsOf (bits n) n).take (roundCount n d)) (by omega)
  obtain ⟨cells, below, identity, count, places, lowest, width⟩ := inv
  rw [len] at identity count places
  rw [val_divisor] at below identity
  rw [length_digitsOf] at cells
  rw [val_take, val_digitsOf_of_lt (lt_two_pow_bits n), Nat.add_comm, Nat.div_add_mod] at identity
  have u := (Nat.div_mod_unique (a := n) (b := d) (c := val (divide n d).buffer)
    (d := val (divide n d).quotient) hd).2 ⟨by omega, below⟩
  have k0 : (divide n d).k = 0 := by omega
  refine ⟨u.1.symm, u.2.symm, places, cells, k0, by omega, ?_⟩
  rw [width, k0, u.1]; simp

/-! ## The last sweep for x ≥ 0: down, over s -/

/-- The digits of the quotient and of the remainder that the second pass forms, each cut to the
width that the first pass noted. -/
structure Emitted where
  quotient : List Bool
  remainder : List Bool
deriving DecidableEq, Repr

/-- The row `funded`. -/
def emitFunded (n d : Nat) : Emitted :=
  let st := divide n d
  let s := st.buffer.take (bits d)
  ⟨st.quotient.take st.widthQ, s.take (noteDown 0 s)⟩

/-- The list of the digits of m at its own width. -/
def digitsOfNat (m : Nat) : List Bool := digitsOf (bits m) m

theorem val_digitsOfNat (m : Nat) : val (digitsOfNat m) = m := val_divisor m

theorem buffer_low {n d : Nat} (hd : 1 ≤ d) (h : bits d ≤ bits n) :
    val ((divide n d).buffer.take (bits d)) = n % d ∧
      ((divide n d).buffer.take (bits d)).length = bits d := by
  obtain ⟨_, s, _, len, _, _, _⟩ := divide_right hd h
  constructor
  · rw [val_take, s, Nat.mod_eq_of_lt]
    exact Nat.lt_trans (Nat.mod_lt _ hd) (lt_two_pow_bits d)
  · rw [List.length_take, len]; omega

/-- The rounds have room for the quotient: bits ⌊n/d⌋ ≤ K. -/
theorem bits_div_le {n d : Nat} (hd : 1 ≤ d) (h : bits d ≤ bits n) :
    bits (n / d) ≤ roundCount n d := by
  obtain ⟨q, _, len, _⟩ := divide_right hd h
  apply (lt_two_pow_iff_bits_le (by unfold roundCount; omega)).1
  rw [← q, ← len]; exact val_lt _

/-- **Funded, x ≥ 0:** the second pass forms exactly the digits of ⌊n/d⌋ and of n mod d. -/
theorem emitFunded_right {n d : Nat} (hd : 1 ≤ d) (h : bits d ≤ bits n) :
    emitFunded n d = ⟨digitsOfNat (n / d), digitsOfNat (n % d)⟩ := by
  obtain ⟨q, _, len, _, _, _, w⟩ := divide_right hd h
  have ⟨s, sl⟩ := buffer_low hd h
  have bd := bits_pos d
  have ne : (divide n d).buffer.take (bits d) ≠ [] := by
    intro e; rw [e] at sl; simp at sl; omega
  have wr := noteDown_right ne
  have sle : bits (n % d) ≤ bits d := bits_mono (Nat.le_of_lt (Nat.mod_lt _ hd))
  simp only [emitFunded, digitsOfNat]
  congr 1
  · rw [take_eq_digitsOf (by rw [w, q]) (by rw [w, len]; exact bits_div_le hd h), q]
  · rw [take_eq_digitsOf wr (by rw [wr, s, sl]; exact sle), s]

/-! ## The last sweep for x < 0: up, over |y| − s -/

/-- What the sweep up leaves: the digits of the difference, the last borrow, and the two noted
widths (0: no digit 1 seen). -/
structure Complement where
  digits : List Bool
  borrow : Bool
  widthS : Nat
  widthR : Nat
deriving DecidableEq, Repr

/-- SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "At each place it takes the digit of |y|−s with borrow. It notes the highest 1 of s and the highest 1 of |y|−s." -/
def complementUp (i : Nat) (borrow : Bool) (widthS widthR : Nat) :
    List Bool → List Bool → Complement
  | y :: ys, s :: ss =>
    let r := subDigit y s borrow
    let rest := complementUp (i + 1) (subBorrow y s borrow) (if s then i + 1 else widthS)
      (if r then i + 1 else widthR) ys ss
    { rest with digits := r :: rest.digits }
  | _, _ => ⟨[], borrow, widthS, widthR⟩

/-- The one sweep does three things at once: subtract, and note two widths. -/
theorem complementUp_eq (i : Nat) (c : Bool) (ws wr : Nat) (ys ss : List Bool)
    (h : ys.length = ss.length) :
    complementUp i c ws wr ys ss = ⟨(subtractUp ys ss c).1, (subtractUp ys ss c).2,
      noteUp i ws ss, noteUp i wr (subtractUp ys ss c).1⟩ := by
  induction ys generalizing ss i c ws wr with
  | nil => cases ss with
    | nil => rfl
    | cons s ss => simp at h
  | cons y ys ih => cases ss with
    | nil => simp at h
    | cons s ss =>
      rw [complementUp, ih _ _ _ _ _ (by simpa using h)]
      simp only [subtractUp, noteUp]

/-- **The sweep is right.** For s < d it forms d−s at the places of d, no borrow is left, the noted
width of s is 0 exactly if s = 0, and the noted width of d−s is its width. -/
theorem complement_right {ds ss : List Bool} (h : ds.length = ss.length) (lt : val ss < val ds) :
    let c := complementUp 0 false 0 0 ds ss
    val c.digits = val ds - val ss ∧ c.digits.length = ds.length ∧ c.borrow = false ∧
      (c.widthS = 0 ↔ val ss = 0) ∧ c.widthR = bits (val ds - val ss) := by
  have ⟨b, v⟩ := subtractUp_right ds ss h
  have v := v (Nat.le_of_lt lt)
  have p := bits_pos (val ss)
  simp only [complementUp_eq _ _ _ _ _ _ h, noteUp_spec, v]
  refine ⟨trivial, length_subtractUp _ _ _ h, b.2 (Nat.le_of_lt lt), ?_, ?_⟩
  · by_cases z : val ss = 0
    · simp [z]
    · simp only [z, ite_false, iff_false]; omega
  · have : ¬ val ds - val ss = 0 := by omega
    simp [this]

/-- The row `funded-negative`. If no 1 of s was seen, |q| = Q and r = 0, whose one digit is the
digit 0 of s at place 0. Else the digits of Q+1 from t, and those of |y|−s.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "In the second pass the sweep writes r: its digit at each place below the width of r, or the one digit 0 if s = 0."
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "Then Q+1 has the digits of Q above t, 1 at t, and 0 below." -/
def emitFundedNegative (n d : Nat) : Emitted :=
  let st := divide n d
  let s := st.buffer.take (bits d)
  let c := complementUp 0 false 0 0 (digitsOf (bits d) d) s
  if c.widthS = 0 then ⟨st.quotient.take st.widthQ, s.take 1⟩
  else ⟨(plusOne st.lowest st.quotient).take (max st.widthQ (st.lowest + 1)), c.digits.take c.widthR⟩

/-- **Funded, x < 0:** the second pass forms exactly the digits of |q| and r. -/
theorem emitFundedNegative_right {n d : Nat} (hd : 1 ≤ d) (h : bits d ≤ bits n) :
    emitFundedNegative n d =
      if n % d = 0 then ⟨digitsOfNat (n / d), digitsOfNat 0⟩
      else ⟨digitsOfNat (n / d + 1), digitsOfNat (d - n % d)⟩ := by
  obtain ⟨q, _, len, _, _, t, w⟩ := divide_right hd h
  have ⟨s, sl⟩ := buffer_low hd h
  have lt := Nat.mod_lt n hd
  have ⟨cv, cl, _, cs, cr⟩ := complement_right
    (ds := digitsOf (bits d) d) (ss := (divide n d).buffer.take (bits d))
    (by rw [length_digitsOf, sl]) (by rw [s, val_divisor]; exact lt)
  rw [val_divisor, s] at cv cr
  rw [length_digitsOf] at cl
  rw [s] at cs
  have bd := bits_pos d
  simp only [emitFundedNegative, cs]
  split
  · next z =>
    simp only [digitsOfNat]
    congr 1
    · rw [take_eq_digitsOf (by rw [w, q]) (by rw [w, len]; exact bits_div_le hd h), q]
    · have := take_eq_digitsOf (l := (divide n d).buffer.take (bits d)) (w := 1)
        (by rw [s, z]; rfl) (by omega)
      rw [this, s, z]
  · next z =>
    have tl := lowestZero_le (divide n d).quotient
    have qv := val_plusOne (divide n d).quotient
    have wn := bits_succ_noted (divide n d).quotient
    have wq := bits_div_le hd h
    rw [← t] at tl qv wn
    rw [q] at qv wn
    have ql := length_plusOne (divide n d).quotient _ tl
    simp only [digitsOfNat]
    congr 1
    · rw [take_eq_digitsOf (by rw [w, qv, wn]) ?_, qv]
      rw [w, ql, len]; rw [len] at tl; split <;> omega
    · rw [take_eq_digitsOf (by rw [cv, cr]) ?_, cv]
      rw [cr, cl]; exact bits_mono (by omega)

/-- The digit at place K is formed exactly if t = K and s ≠ 0.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "It is carried out if t = K and s ≠ 0, otherwise skipped." -/
theorem place_K_formed {n d : Nat} (hd : 1 ≤ d) (h : bits d ≤ bits n) :
    (emitFundedNegative n d).quotient.length = roundCount n d + 1 ↔
      (divide n d).lowest = roundCount n d ∧ n % d ≠ 0 := by
  obtain ⟨q, _, len, _, _, t, _⟩ := divide_right hd h
  have wq := bits_div_le hd h
  have wn := bits_succ_noted (divide n d).quotient
  have tl := lowestZero_le (divide n d).quotient
  rw [← t] at wn tl
  rw [q] at wn
  rw [emitFundedNegative_right hd h]
  split
  · next z => simp only [digitsOfNat, length_digitsOf]; omega
  · next z => simp only [digitsOfNat, length_digitsOf]; omega

/-! ## The schedules give the pair of `Division.lean` -/

/-- **Funded, x ≥ 0,** for numbers. -/
theorem schedule_funded {x y : Number} (h : divRow x y = .funded) :
    quotRem x y = (signed y.isNegative (val (emitFunded x.magnitude y.magnitude).quotient),
      natural (val (emitFunded x.magnitude y.magnitude).remainder)) := by
  have hr := h
  unfold divRow at h
  split at h
  · cases h
  · next hy =>
    split at h
    · split at h <;> cases h
    · next hw =>
      rw [emitFunded_right (Nat.pos_of_ne_zero hy) (Nat.le_of_not_lt hw)]
      simp only [quotRem, hr, rowPair, val_digitsOfNat]

/-- **Funded, x < 0,** for numbers. -/
theorem schedule_fundedNegative {x y : Number} (h : divRow x y = .fundedNegative) :
    quotRem x y = (signed (!y.isNegative) (val (emitFundedNegative x.magnitude y.magnitude).quotient),
      natural (val (emitFundedNegative x.magnitude y.magnitude).remainder)) := by
  have hr := h
  unfold divRow at h
  split at h
  · cases h
  · next hy =>
    split at h
    · split at h <;> cases h
    · next hw =>
      rw [emitFundedNegative_right (Nat.pos_of_ne_zero hy) (Nat.le_of_not_lt hw)]
      simp only [quotRem, hr, rowPair]
      split <;> simp only [val_digitsOfNat]

/-- **Short, x < 0.** The upward pass over b places gives the remainder |y|−|x| and its width.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "An upward pass of b columns finds bits(r)." -/
theorem schedule_shortNegative {n d : Nat} (h : bits n < bits d) :
    let c := complementUp 0 false 0 0 (digitsOf (bits d) d) (digitsOf (bits d) n)
    val c.digits = d - n ∧ c.borrow = false ∧ c.widthR = bits (d - n) := by
  have lt := compare_width h
  have vn : val (digitsOf (bits d) n) = n :=
    val_digitsOf_of_lt (Nat.lt_trans lt (lt_two_pow_bits d))
  have ⟨v, _, b, _, r⟩ := complement_right (ds := digitsOf (bits d) d) (ss := digitsOf (bits d) n)
    (by simp only [length_digitsOf]) (by rw [vn, val_divisor]; exact lt)
  rw [vn, val_divisor] at v r
  exact ⟨v, b, r⟩

/-- **The pass of a difference.** Over m = max(a,b) places both differences are kept. The borrow
tells which one is the magnitude, and at least one has none.
SOURCE cloud-deliveries/2026-12-23-integers/PAGE.md: "One upward pass of m columns therefore keeps both differences, |x|−|y| and |y|−|x|: two borrows, and for each the highest place with a digit 1." -/
theorem difference_pass (n d : Nat) :
    let m := max (bits n) (bits d)
    let left := subtractUp (digitsOf m n) (digitsOf m d) false
    let right := subtractUp (digitsOf m d) (digitsOf m n) false
    (left.2 = false ↔ d ≤ n) ∧ (d ≤ n → val left.1 = n - d ∧ max 1 (noteUp 0 0 left.1) = bits (n - d)) ∧
      (right.2 = false ↔ n ≤ d) ∧
      (n ≤ d → val right.1 = d - n ∧ max 1 (noteUp 0 0 right.1) = bits (d - n)) := by
  have vn : val (digitsOf (max (bits n) (bits d)) n) = n := val_digitsOf_of_lt
    ((lt_two_pow_iff_bits_le (by have := bits_pos n; omega)).2 (Nat.le_max_left _ _))
  have vd : val (digitsOf (max (bits n) (bits d)) d) = d := val_digitsOf_of_lt
    ((lt_two_pow_iff_bits_le (by have := bits_pos n; omega)).2 (Nat.le_max_right _ _))
  have l := subtractUp_right (digitsOf (max (bits n) (bits d)) n)
    (digitsOf (max (bits n) (bits d)) d) (by simp only [length_digitsOf])
  have r := subtractUp_right (digitsOf (max (bits n) (bits d)) d)
    (digitsOf (max (bits n) (bits d)) n) (by simp only [length_digitsOf])
  rw [vn, vd] at l r
  have w (k : Nat) : max 1 (if k = 0 then 0 else 0 + bits k) = bits k := by
    have := bits_pos k
    split
    · next z => subst z; rfl
    · omega
  refine ⟨l.1, fun h => ⟨l.2 h, ?_⟩, r.1, fun h => ⟨r.2 h, ?_⟩⟩
  · rw [noteUp_spec, l.2 h, w]
  · rw [noteUp_spec, r.2 h, w]

/-- −28 by 9: Q = 3, all K = 2 digits are 1, t = K, and Q+1 = 4 needs the digit at place K. -/
example : (divide 28 9).lowest = 2 ∧ emitFundedNegative 28 9 = ⟨digitsOfNat 4, digitsOfNat 8⟩ := by
  decide

end LoomE3.Integers
