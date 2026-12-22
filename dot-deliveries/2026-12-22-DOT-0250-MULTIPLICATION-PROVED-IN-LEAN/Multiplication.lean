import Lean
/-!
PROPOSED author draft for card 0250. Lean 4 core only; not compiled in this lane.
C line references are to the hash-bound 0246 mul_annotated.c.txt, NOT to an
installed implementation. All digits are unbounded mathematical Nat elements,
with explicit hypotheses bounding them by B. No C objects are modelled.

The core proof uses definitional equality, induction/cases, explicit rewriting,
simp only with named laws, ac_rfl on displayed sums/products, and decide on
closed numeral/list equations. Review the core lemma names in CORE-FACTS.md.
No solver, external library or theorem assumption other than the stated hypotheses.
-/

namespace Dot0250

def B : Nat := 4294967296

-- C 6–7: little-endian mathematical value. Horner is definitionally convenient.
def value : List Nat → Nat
  | [] => 0
  | d :: ds => d + B * value ds

-- Mathematical natural words; zero may occur in any position of the untrimmed list.
def words : List Nat → Prop
  | [] => True
  | d :: ds => d < B ∧ words ds

-- C 30–32: zero-initialize. The active window has ny zero words;
-- its as-yet-unread suffix consists of nx further zeros (see REPORT).
def zeros : Nat → List Nat
  | 0 => []
  | n+1 => 0 :: zeros n

-- C 43–47: wide temporary, then low word and incoming carry for the next step.
def accumulator (a b d c : Nat) : Nat := a*b+d+c
def step (a b d c : Nat) : Nat × Nat :=
  (accumulator a b d c % B, accumulator a b d c / B)

-- C 37,42–51: consume the original active ny words as they are replaced.
-- The final [c] stands for the store into the next, untouched zero word.
-- Off-contract zs shorter than ys maps to []; no result is asserted there.
def row (a : Nat) : List Nat → List Nat → Nat → List Nat
  | [], _, c => [c]
  | b :: bs, d :: ds, c =>
      let p := step a b d c
      p.1 :: row a bs ds p.2
  | _ :: _, [], _ => []

def low : List Nat → Nat
  | [] => 0
  | d :: _ => d
def high : List Nat → List Nat
  | [] => []
  | _ :: ds => ds

-- C 36–52: slide the active window after each row. Freeze the first
-- word; the remaining ny words are the next active window.
-- At the last row, return the remaining window (all N words accounted for).
def rows (ys : List Nat) : List Nat → List Nat → List Nat
  | [], zs => zs
  | a :: as, zs =>
      let r := row a ys zs 0
      low r :: rows ys as (high r)

-- C 30–52, active window version of the full, untrimmed array.
def full (xs ys : List Nat) : List Nat :=
  rows ys xs (zeros ys.length)

-- A second, direct C-shaped functionalization keeps the extra untouched
-- storage in the list. The base case overwrites its next word with carry.
-- C 42–51. Out-of-contract missing destination is totalized to [].
def overwriteRow (a : Nat) : List Nat → List Nat → Nat → List Nat
  | [], _ :: ds, c => c :: ds
  | [], [], _ => []
  | b :: bs, d :: ds, c =>
      let p := step a b d c
      p.1 :: overwriteRow a bs ds p.2
  | _ :: _, [], _ => []

-- C 36–52; the whole remaining buffer is passed across each recursive row.
def bufferRows (ys : List Nat) : List Nat → List Nat → List Nat
  | [], zs => zs
  | a :: as, zs =>
      let r := overwriteRow a ys zs 0
      low r :: bufferRows ys as (high r)

def bufferFull (xs ys : List Nat) : List Nat :=
  bufferRows ys xs (zeros (xs.length+ys.length))

-- C 54–59: drop only the high zero suffix; retain one zero word if all zero.
-- Internal trimAux can return []; the public trim cannot.
def trimAux : List Nat → List Nat
  | [] => []
  | d :: ds =>
      match trimAux ds with
      | [] => if d = 0 then [] else [d]
      | e :: es => d :: e :: es
def trim (ds : List Nat) : List Nat :=
  match trimAux ds with
  | [] => [0]
  | d :: ds => d :: ds
def product (xs ys : List Nat) : List Nat := trim (full xs ys)

-- Canonical positive tail: the last word is nonzero. No restriction on lower words.
def topNonzero : List Nat → Prop
  | [] => False
  | d :: ds =>
      match ds with
      | [] => d ≠ 0
      | _ :: _ => topNonzero ds

/- Step theorems. -/

/-- The decimal constant is exactly the C word base. It exceeds zero.
    Closed computation is sufficient. -/
theorem B_eq : B = 2^32 := by decide
theorem B_pos : 0 < B := by decide

/-- The carry splitting identity is division with remainder, reordered.
    This is the value equation of the C low conversion and high shift. -/
theorem step_value (a b d c : Nat) :
    (step a b d c).1 + B * (step a b d c).2 = a*b+d+c := by
  exact Nat.mod_add_div (accumulator a b d c) B

/-- The wide sum stays below B². Each bounded digit is at most B−1.
    Monotonicity of multiplication and addition reduces the proof to the
    closed numerical inequality (B−1)²+2(B−1)<B². -/
theorem accumulator_lt (a b d c : Nat)
    (ha : a < B) (hb : b < B) (hd : d < B) (hc : c < B) :
    accumulator a b d c < B*B := by
  change a < Nat.succ 4294967295 at ha
  change b < Nat.succ 4294967295 at hb
  change d < Nat.succ 4294967295 at hd
  change c < Nat.succ 4294967295 at hc
  have ha' : a ≤ 4294967295 := Nat.le_of_lt_succ ha
  have hb' : b ≤ 4294967295 := Nat.le_of_lt_succ hb
  have hd' : d ≤ 4294967295 := Nat.le_of_lt_succ hd
  have hc' : c ≤ 4294967295 := Nat.le_of_lt_succ hc
  have hp : a*b ≤ 4294967295*4294967295 := Nat.mul_le_mul ha' hb'
  have hpd : a*b+d ≤ 4294967295*4294967295+4294967295 :=
    Nat.add_le_add hp hd'
  have hsum : accumulator a b d c ≤
      4294967295*4294967295+4294967295+4294967295 :=
    Nat.add_le_add hpd hc'
  have hmax : 4294967295*4294967295+4294967295+4294967295 < B*B := by decide
  exact Nat.lt_of_le_of_lt hsum hmax

/-- C's low word is in range by the remainder bound; the high carry is in range
    since the quotient of a number below B² by the positive B is below B.
    If the exact core div_lt_iff_lt_mul signature differs, its forward-bound
    argument also follows from step_value and B*carry ≤ accumulator. -/
theorem step_words (a b d c : Nat)
    (ha : a < B) (hb : b < B) (hd : d < B) (hc : c < B) :
    (step a b d c).1 < B ∧ (step a b d c).2 < B := by
  constructor
  · exact Nat.mod_lt (accumulator a b d c) B_pos
  · exact (Nat.div_lt_iff_lt_mul B_pos).2 (accumulator_lt a b d c ha hb hd hc)

/-- A useful numeric form of the 64-bit bound for C 43–47. -/
theorem accumulator_u64 (a b d c : Nat)
    (ha : a < B) (hb : b < B) (hd : d < B) (hc : c < B) :
    accumulator a b d c ≤ 18446744073709551615 := by
  have h := accumulator_lt a b d c ha hb hd hc
  change accumulator a b d c < Nat.succ 18446744073709551615 at h
  exact Nat.le_of_lt_succ h

/- Row theorems. No bound hypotheses are needed to prove value; range is separate. -/

/-- In a correctly aligned row, one word is returned for each y digit plus its
    final carry. Induct on y and remove a matching old output word each step. -/
theorem row_length (a : Nat) (ys zs : List Nat) (c : Nat)
    (hlen : zs.length = ys.length) :
    (row a ys zs c).length = ys.length+1 := by
  induction ys generalizing zs c with
  | nil =>
    cases zs with
    | nil => rfl
    | cons z zs => simp at hlen
  | cons b bs ih =>
    cases zs with
    | nil => simp at hlen
    | cons d ds =>
      have htail : ds.length = bs.length := Nat.succ.inj hlen
      let p := step a b d c
      change (row a bs ds p.2).length+1 = (bs.length+1)+1
      rw [ih ds p.2 htail]

/-- This explicit algebra is the inductive row step. Expand each product over
    addition, group low+B*carry, use the splitting identity, and regroup.
    ac_rfl is used only after expanding distributivity. -/
theorem row_algebra (a b d c y z l h : Nat)
    (hs : l+B*h = a*b+d+c) :
    l+B*(a*y+z+h) = a*(b+B*y)+(d+B*z)+c := by
  calc
    l+B*(a*y+z+h) = (l+B*h)+B*(a*y+z) := by
      simp only [Nat.mul_add] <;> ac_rfl
    _ = (a*b+d+c)+B*(a*y+z) := by rw [hs]
    _ = a*(b+B*y)+(d+B*z)+c := by
      simp only [Nat.mul_add] <;> ac_rfl

/-- C row 42–51: value of the row equals a*V(y)+V(old active window)+carry.
    At the end the remaining carry is the final store. The inductive
    step is exactly row_algebra, taking the lower old output word into account. -/
theorem row_value (a : Nat) (ys zs : List Nat) (c : Nat)
    (hlen : zs.length = ys.length) :
    value (row a ys zs c) = a*value ys + value zs + c := by
  induction ys generalizing zs c with
  | nil =>
    cases zs with
    | nil => simp [row, value]
    | cons d ds => simp at hlen
  | cons b bs ih =>
    cases zs with
    | nil => simp at hlen
    | cons d ds =>
      have htail : ds.length = bs.length := Nat.succ.inj hlen
      let p := step a b d c
      have hp : p.1+B*p.2 = a*b+d+c := step_value a b d c
      change p.1+B*value (row a bs ds p.2) =
        a*(b+B*value bs)+(d+B*value ds)+c
      rw [ih ds p.2 htail]
      exact row_algebra a b d c (value bs) (value ds) p.1 p.2 hp

/-- Row range induction: all old and operand words and the incoming carry are
    below B. step_words maintains carry and emits a bounded digit; the last
    carry is bounded too. -/
theorem row_words (a : Nat) (ys zs : List Nat) (c : Nat)
    (ha : a < B) (hy : words ys) (hz : words zs) (hc : c < B)
    (hlen : zs.length = ys.length) :
    words (row a ys zs c) := by
  induction ys generalizing zs c with
  | nil =>
    cases zs with
    | nil => exact ⟨hc, True.intro⟩
    | cons d ds => simp at hlen
  | cons b bs ih =>
    cases zs with
    | nil => simp at hlen
    | cons d ds =>
      have htail : ds.length = bs.length := Nat.succ.inj hlen
      have hy' : b < B ∧ words bs := hy
      have hz' : d < B ∧ words ds := hz
      let p := step a b d c
      have hp : p.1 < B ∧ p.2 < B :=
        step_words a b d c ha hy'.1 hz'.1 hc
      change p.1 < B ∧ words (row a bs ds p.2)
      exact ⟨hp.1, ih ds p.2 hy'.2 hz'.2 hp.2 htail⟩

/-- The head/tail view is Horner decomposition, including the empty list.
    A nonempty valid row shrinks by one to give the next aligned window. -/
theorem split_value (ds : List Nat) :
    value ds = low ds+B*value (high ds) := by
  cases ds with
  | nil => simp [value, low, high]
  | cons d ds => rfl

theorem high_length (r : List Nat) (n : Nat) (h : r.length = n+1) :
    (high r).length = n := by
  cases r with
  | nil => simp at h
  | cons d ds => exact Nat.succ.inj h

/-- A list of words decomposes into a bounded low and bounded tail:
    for the empty list the low is the defined zero. -/
theorem split_words (r : List Nat) (h : words r) :
    low r < B ∧ words (high r) := by
  cases r with
  | nil => exact ⟨B_pos, True.intro⟩
  | cons d ds => exact h

/- Whole product theorems. -/

/-- In C 36–52, each row's low digit is finalized. After sliding, the product
    of remaining xs and y is added to the higher window. By row_value and
    the induction hypothesis, the full value is V(xs)*V(ys)+V(old window).
    All recursions here are over the finite list xs. -/
theorem rows_value (ys xs zs : List Nat) (hlen : zs.length = ys.length) :
    value (rows ys xs zs) = value xs*value ys+value zs := by
  induction xs generalizing zs with
  | nil => simp [rows, value]
  | cons a as ih =>
    let r := row a ys zs 0
    have hrlen : r.length = ys.length+1 := row_length a ys zs 0 hlen
    have htail : (high r).length = ys.length := high_length r ys.length hrlen
    have hr : value r = a*value ys+value zs := by
      simpa [r] using row_value a ys zs 0 hlen
    change low r+B*value (rows ys as (high r)) =
      (a+B*value as)*value ys+value zs
    rw [ih (high r) htail]
    calc
      low r+B*(value as*value ys+value (high r)) =
          value r+(B*value as)*value ys := by
        rw [split_value r]
        simp only [Nat.mul_add] <;> ac_rfl
      _ = (a*value ys+value zs)+(B*value as)*value ys := by rw [hr]
      _ = (a+B*value as)*value ys+value zs := by
        simp only [Nat.add_mul] <;> ac_rfl

/-- The initializer produces exactly the stated count, all words zero.
    These three elementary inductions establish the C zero-window premise. -/
theorem zeros_length (n : Nat) : (zeros n).length = n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [zeros, ih]

theorem zeros_value (n : Nat) : value (zeros n) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp [zeros, value, ih]

theorem zeros_words (n : Nat) : words (zeros n) := by
  induction n with
  | zero => exact True.intro
  | succ n ih => exact ⟨B_pos, ih⟩

/-- Taking the old window to be zero in rows_value proves exactly the
    untrimmed product (not an assumed arithmetic multiplication model). -/
theorem full_value (xs ys : List Nat) :
    value (full xs ys) = value xs*value ys := by
  unfold full
  rw [rows_value ys xs (zeros ys.length) (zeros_length ys.length)]
  rw [zeros_value, Nat.add_zero]

/-- The emitted low is bounded and so is the next active window. Induction
    over rows therefore gives the range of every untrimmed output word. -/
theorem rows_words (ys xs zs : List Nat)
    (hy : words ys) (hx : words xs) (hz : words zs)
    (hlen : zs.length = ys.length) :
    words (rows ys xs zs) := by
  induction xs generalizing zs with
  | nil => exact hz
  | cons a as ih =>
    have hx' : a < B ∧ words as := hx
    let r := row a ys zs 0
    have hrlen : r.length = ys.length+1 := row_length a ys zs 0 hlen
    have htail : (high r).length = ys.length := high_length r ys.length hrlen
    have hwr : words r := row_words a ys zs 0 hx'.1 hy hz B_pos hlen
    have hsplit := split_words r hwr
    change low r < B ∧ words (rows ys as (high r))
    exact ⟨hsplit.1, ih (high r) hx'.2 hsplit.2 htail⟩

/-- In particular the initial zeros are valid words. -/
theorem full_words (xs ys : List Nat) (hx : words xs) (hy : words ys) :
    words (full xs ys) :=
  rows_words ys xs (zeros ys.length) hy hx (zeros_words ys.length) (zeros_length ys.length)

/-- Each outer step emits one word and preserves the active window length.
    When xs is exhausted exactly ny words remain. This is nx+ny, C 22,31. -/
theorem rows_length (ys xs zs : List Nat) (hlen : zs.length = ys.length) :
    (rows ys xs zs).length = xs.length+ys.length := by
  induction xs generalizing zs with
  | nil => simpa [rows] using hlen
  | cons a as ih =>
    let r := row a ys zs 0
    have hrlen : r.length = ys.length+1 := row_length a ys zs 0 hlen
    have htail : (high r).length = ys.length := high_length r ys.length hrlen
    change (rows ys as (high r)).length+1 = (as.length+1)+ys.length
    rw [ih (high r) htail]
    ac_rfl

theorem full_length (xs ys : List Nat) :
    (full xs ys).length = xs.length+ys.length :=
  rows_length ys xs (zeros ys.length) (zeros_length ys.length)

/- Exact buffer correspondence, to connect the active window proof to C. -/

/-- C's local update touches precisely the aligned active row and the word
    following it. The extra suffix (all untouched words) is returned
    unchanged. Induct on the paired list, ending at the carry store. -/
theorem overwrite_row (a : Nat) (ys zs suffix : List Nat) (c : Nat)
    (hlen : zs.length = ys.length) :
    overwriteRow a ys (zs ++ (0::suffix)) c = row a ys zs c ++ suffix := by
  induction ys generalizing zs c with
  | nil =>
    cases zs with
    | nil => rfl
    | cons d ds => simp at hlen
  | cons b bs ih =>
    cases zs with
    | nil => simp at hlen
    | cons d ds =>
      have ht : ds.length = bs.length := Nat.succ.inj hlen
      let p := step a b d c
      change p.1 :: overwriteRow a bs (ds ++ (0::suffix)) p.2 =
        p.1 :: (row a bs ds p.2 ++ suffix)
      rw [ih ds p.2 ht]

/-- For a nonempty active row, appending untouched words cannot change its low;
    the high is its former high followed by just those untouched words. -/
theorem split_append (r s : List Nat) (n : Nat) (h : r.length = n+1) :
    low (r++s) = low r ∧ high (r++s) = high r++s := by
  cases r with
  | nil => simp at h
  | cons d ds => exact ⟨rfl, rfl⟩

/-- The remaining fixed buffer has ny active words then one zero per remaining
    row. The first zero is the final store; the rest are unchanged by
    overwrite_row. Freeze low, pass the shorter buffer to the induction
    hypothesis. Thus the direct C-shaped and active-window functions agree. -/
theorem buffer_rows_agree (ys xs zs : List Nat) (hlen : zs.length = ys.length) :
    bufferRows ys xs (zs ++ zeros xs.length) = rows ys xs zs := by
  induction xs generalizing zs with
  | nil => simp [bufferRows, rows, zeros]
  | cons a as ih =>
    let r := row a ys zs 0
    have hrow : r.length = ys.length+1 := row_length a ys zs 0 hlen
    have htail : (high r).length = ys.length := high_length r ys.length hrow
    have hov : overwriteRow a ys (zs ++ zeros (a::as).length) 0 =
          r ++ zeros as.length := by
      change overwriteRow a ys (zs ++ (0::zeros as.length)) 0 =
          r ++ zeros as.length
      exact overwrite_row a ys zs (zeros as.length) 0 hlen
    have hs := split_append r (zeros as.length) ys.length hrow
    change low (overwriteRow a ys (zs ++ zeros (a::as).length) 0) ::
      bufferRows ys as (high (overwriteRow a ys (zs ++ zeros (a::as).length) 0)) =
      low r :: rows ys as (high r)
    rw [hov, hs.1, hs.2, ih (high r) htail]

/-- Two zero blocks concatenate to the longer zero block. This establishes
    the initial C buffer as an active zero window followed by untouched zeros. -/
theorem zeros_add (n m : Nat) : zeros (n+m) = zeros n ++ zeros m := by
  induction n with
  | zero => simp [zeros]
  | succ n ih => simp [Nat.succ_add, zeros, ih]

theorem buffer_full_agree (xs ys : List Nat) :
    bufferFull xs ys = full xs ys := by
  unfold bufferFull full
  rw [Nat.add_comm xs.length ys.length, zeros_add]
  exact buffer_rows_agree ys xs (zeros ys.length) (zeros_length ys.length)

/-- Hence the direct C-shaped list function satisfies the same exact product,
    bounded words and untrimmed capacity. These are arithmetic, not physical
    memory-state theorems. -/
theorem buffer_full_value (xs ys : List Nat) :
    value (bufferFull xs ys) = value xs*value ys := by
  rw [buffer_full_agree, full_value]

theorem buffer_full_words (xs ys : List Nat) (hx : words xs) (hy : words ys) :
    words (bufferFull xs ys) := by
  rw [buffer_full_agree]
  exact full_words xs ys hx hy

theorem buffer_full_length (xs ys : List Nat) :
    (bufferFull xs ys).length = xs.length+ys.length := by
  rw [buffer_full_agree, full_length]

/- Trimming theorems. -/

/-- trimAux deletes a suffix consisting only of zero words. Induct from the
    high end: if the remaining tail is empty and d=0, extend that suffix;
    otherwise keep d. This is the C loop 54–58 before its one-word floor. -/
theorem trimAux_suffix (xs : List Nat) :
    ∃ k : Nat, xs = trimAux xs ++ zeros k := by
  induction xs with
  | nil => exact ⟨0, rfl⟩
  | cons d ds ih =>
    obtain ⟨k, hk⟩ := ih
    cases h : trimAux ds with
    | nil =>
      have hds : ds = zeros k := by simpa [h] using hk
      by_cases hd : d = 0
      · refine ⟨k+1, ?_⟩
        simp only [trimAux, h, if_pos hd, List.nil_append, zeros]
        rw [hd, hds]
      · refine ⟨k, ?_⟩
        simp only [trimAux, h, if_neg hd, List.cons_append, List.nil_append]
        rw [hds]
    | cons e es =>
      have hds : ds = (e::es) ++ zeros k := by simpa [h] using hk
      refine ⟨k, ?_⟩
      simp only [trimAux, h, List.cons_append]
      rw [hds]

/-- trimAux is either empty or has a nonzero top. A zero last candidate
    disappears, while a surviving nonempty tail supplies its nonzero top. -/
theorem trimAux_top (xs : List Nat) :
    trimAux xs = [] ∨ topNonzero (trimAux xs) := by
  induction xs with
  | nil => exact Or.inl rfl
  | cons d ds ih =>
    cases h : trimAux ds with
    | nil =>
      by_cases hd : d = 0
      · left
        simp [trimAux, h, hd]
      · right
        simpa [trimAux, h, hd, topNonzero] using hd
    | cons e es =>
      have ht : topNonzero (e::es) := by
        have hi : (e::es) = [] ∨ topNonzero (e::es) := by
          simpa only [h] using ih
        cases hi with
        | inl he => cases he
        | inr he => exact he
      right
      simpa [trimAux, h, topNonzero] using ht

/-- Value is unchanged by trimAux. When no high word survives, the tail
    had value zero by induction, so either retaining or discarding a zero d
    gives the same value. Otherwise preserve d and the same-valued tail. -/
theorem trimAux_value (xs : List Nat) : value (trimAux xs) = value xs := by
  induction xs with
  | nil => rfl
  | cons d ds ih =>
    cases h : trimAux ds with
    | nil =>
      have hzero : value ds = 0 := by simpa [h, value] using ih.symm
      by_cases hd : d = 0
      · simp [trimAux, h, hd, value, hzero]
      · simp [trimAux, h, hd, value, hzero]
    | cons e es =>
      calc
        value (trimAux (d::ds)) = d+B*value (trimAux ds) := by
          simp [trimAux, h, value]
        _ = value (d::ds) := by
          exact congrArg (fun t => d+B*t) ih

/-- A public zero word replaces a completely empty internal prefix. Both
    have zero value. Otherwise trim is identical to trimAux. -/
theorem trim_value (xs : List Nat) : value (trim xs) = value xs := by
  have hval := trimAux_value xs
  cases h : trimAux xs with
  | nil => simpa [trim, h, value] using hval
  | cons d ds => simpa [trim, h] using hval

/-- Deleting high zeros cannot introduce an out-of-range digit. In the empty
    case of the public trim, the new singleton zero is a bounded digit. -/
theorem trimAux_words (xs : List Nat) (hw : words xs) :
    words (trimAux xs) := by
  induction xs with
  | nil => exact True.intro
  | cons d ds ih =>
    have hw' : d < B ∧ words ds := hw
    have htail := ih hw'.2
    cases h : trimAux ds with
    | nil =>
      by_cases hd : d = 0
      · simp [trimAux, h, hd, words]
      · simpa [trimAux, h, hd, words] using hw'.1
    | cons e es =>
      have htail' : words (e::es) := by simpa only [h] using htail
      have hres : words (d::e::es) := ⟨hw'.1, htail'⟩
      simpa only [trimAux, h] using hres

theorem trim_words (xs : List Nat) (hw : words xs) : words (trim xs) := by
  have hwa := trimAux_words xs hw
  cases h : trimAux xs with
  | nil =>
    have h0 : words [0] := ⟨B_pos, True.intro⟩
    simpa only [trim, h] using h0
  | cons d ds => simpa only [trim, h] using hwa

/-- No trimmed prefix is longer than the original. If the high tail
    survives, inductive inequality remains after adding one; otherwise
    the result is empty or a singleton, both no longer than the original. -/
theorem trimAux_length_le (xs : List Nat) : (trimAux xs).length ≤ xs.length := by
  induction xs with
  | nil => exact Nat.le_refl 0
  | cons d ds ih =>
    cases h : trimAux ds with
    | nil =>
      by_cases hd : d = 0
      · simp [trimAux, h, hd]
      · simpa [trimAux, h, hd] using Nat.succ_le_succ (Nat.zero_le ds.length)
    | cons e es =>
      have hi : (e::es).length ≤ ds.length := by simpa only [h] using ih
      have hi' : (d::e::es).length ≤ (d::ds).length := Nat.succ_le_succ hi
      simpa only [trimAux, h] using hi'

/-- The caller supplies nonempty capacity. The output has at least one
    retained word and no more than the capacity; this is C 54–59. -/
theorem trim_length (xs : List Nat) (hxs : 1 ≤ xs.length) :
    1 ≤ (trim xs).length ∧ (trim xs).length ≤ xs.length := by
  cases h : trimAux xs with
  | nil =>
    have h1 : 1 ≤ ([0] : List Nat).length := by decide
    have h2 : ([0] : List Nat).length ≤ xs.length := hxs
    simpa only [trim, h] using And.intro h1 h2
  | cons d ds =>
    have h1 : 1 ≤ (d::ds).length := Nat.succ_le_succ (Nat.zero_le ds.length)
    have h2 : (d::ds).length ≤ xs.length := by
      simpa only [h] using trimAux_length_le xs
    simpa only [trim, h] using And.intro h1 h2

/-- The result is canonical: either the specific zero word or a nonempty
    prefix with nonzero top. This excludes an empty encoding of zero. -/
theorem trim_canonical (xs : List Nat) :
    trim xs = [0] ∨ topNonzero (trim xs) := by
  cases h : trimAux xs with
  | nil => left; simp [trim, h]
  | cons d ds =>
    have hi : (d::ds) = [] ∨ topNonzero (d::ds) := by
      simpa only [h] using trimAux_top xs
    cases hi with
    | inl he => cases he
    | inr he =>
      right
      simpa only [trim, h] using he

/-- In the nonempty C buffer the public trim remains an exact prefix:
    in a wholly zero buffer there is one retained zero and the rest are
    removed; otherwise trimAux already supplies that prefix. -/
theorem trim_suffix (xs : List Nat) (hn : 1 ≤ xs.length) :
    ∃ k : Nat, xs = trim xs ++ zeros k := by
  obtain ⟨k, hk⟩ := trimAux_suffix xs
  cases h : trimAux xs with
  | nil =>
    have hx : xs = zeros k := by simpa only [h, List.nil_append] using hk
    cases k with
    | zero =>
      rw [hx] at hn
      simp [zeros] at hn
    | succ k =>
      refine ⟨k, ?_⟩
      simp only [trim, h, List.cons_append, List.nil_append]
      exact hx
  | cons d ds =>
    exact ⟨k, by simpa only [trim, h] using hk⟩

/-- Main theorem: exactly the mathematical product, followed by C's
    canonicalization; no domain premise required for this arithmetic identity.
    The caller's valid-word/nonempty premises are used in the other conclusions. -/
theorem product_value (xs ys : List Nat) :
    value (product xs ys) = value xs*value ys := by
  unfold product
  rw [trim_value, full_value]

theorem product_words (xs ys : List Nat) (hx : words xs) (hy : words ys) :
    words (product xs ys) := trim_words (full xs ys) (full_words xs ys hx hy)

theorem product_length (xs ys : List Nat)
    (hnx : 1 ≤ xs.length) (hny : 1 ≤ ys.length) :
    1 ≤ (product xs ys).length ∧ (product xs ys).length ≤ xs.length+ys.length := by
  have hplus : 1+0 ≤ xs.length+ys.length :=
    Nat.add_le_add hnx (Nat.zero_le ys.length)
  have hcap : 1 ≤ (full xs ys).length := by
    rw [full_length]
    exact hplus
  have ht := trim_length (full xs ys) hcap
  simpa only [product, full_length] using ht

theorem product_canonical (xs ys : List Nat) :
    product xs ys = [0] ∨ topNonzero (product xs ys) :=
  trim_canonical (full xs ys)

-- Final C-shaped list result and its separate arithmetic conclusions.
def cProduct (xs ys : List Nat) : List Nat := trim (bufferFull xs ys)

theorem cProduct_agree (xs ys : List Nat) :
    cProduct xs ys = product xs ys := congrArg trim (buffer_full_agree xs ys)

theorem cProduct_value (xs ys : List Nat) :
    value (cProduct xs ys) = value xs*value ys := by
  rw [cProduct_agree, product_value]

theorem cProduct_words (xs ys : List Nat) (hx : words xs) (hy : words ys) :
    words (cProduct xs ys) := by
  rw [cProduct_agree]
  exact product_words xs ys hx hy

theorem cProduct_length (xs ys : List Nat)
    (hnx : 1 ≤ xs.length) (hny : 1 ≤ ys.length) :
    1 ≤ (cProduct xs ys).length ∧ (cProduct xs ys).length ≤ xs.length+ys.length := by
  rw [cProduct_agree]
  exact product_length xs ys hnx hny

theorem cProduct_canonical (xs ys : List Nat) :
    cProduct xs ys = [0] ∨ topNonzero (cProduct xs ys) := by
  rw [cProduct_agree]
  exact product_canonical xs ys

/- Ten small closed computations for the future independent Lean run.
   The examples are not axioms: decide reduces concrete list equality.
   Their expected values are checked separately in Python (see DESK.json). -/

example : cProduct [0] [0] = [0] := by decide
example : cProduct [0] [1,2] = [0] := by decide
example : cProduct [1] [1] = [1] := by decide
example : cProduct [2] [3] = [6] := by decide
example : cProduct [7] [0,1] = [0,7] := by decide
example : cProduct [4294967295] [2] = [4294967294,1] := by decide
example : cProduct [4294967295] [4294967295] = [1,4294967294] := by decide
example : cProduct [1,1] [1,1] = [1,2,1] := by decide
example : cProduct [0,1] [0,1] = [0,0,1] := by decide
example : cProduct [4294967295,4294967295] [2] = [4294967294,4294967295,1] := by decide

end Dot0250
