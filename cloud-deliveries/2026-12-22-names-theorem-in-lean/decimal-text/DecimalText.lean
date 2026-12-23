import Lean

/- Compiled with Lean 4.33.0 after the mending in MENDING.diff. Only Lean core is requested.
   Nat words with explicit bounds; digits are numeric codes, not Char objects.
   The sealed 0250 input is its HANDOFF, not its Lean definitions. These
   little-endian definitions reconstruct the convention in 0258 §1. -/
namespace LoomDecimal0271

def B : Nat := 4294967296
def R : Nat := 1000000000
def S : Nat := 79228162514264337593543950336
def Q : Nat := 23850053418134191015272426711
def M64 : Nat := B * B - 1

def WordsOK (xs : List Nat) : Prop := ∀ x ∈ xs, x < B
def value : List Nat → Nat
  | [] => 0
  | x :: xs => x + B * value xs

def DigitsOK (ds : List Nat) : Prop := ∀ d ∈ ds, d < 10
def Canonical (ds : List Nat) : Prop :=
  DigitsOK ds ∧ (ds = [0] ∨ ∃ h t, ds = h :: t ∧ 0 < h)

/-- A most-significant-first digit list. Empty is only an internal zero. -/
def readDigits : List Nat → Nat
  | [] => 0
  | d :: ds => d * 10 ^ ds.length + readDigits ds

-- Elementary reusable inequalities. No external algebra tactic.
theorem mulPair {a b c d : Nat} (h : a ≤ b) (j : c ≤ d) :
    a * c ≤ b * d :=
  Nat.le_trans (Nat.mul_le_mul_right c h) (Nat.mul_le_mul_left b j)

theorem mulRightStrict {a b c : Nat} (h : a < b) (hc : 0 < c) :
    a * c < b * c := by
  have h1 : a + 1 ≤ b := h
  have h2 := Nat.mul_le_mul_right c h1
  rw [Nat.add_mul, Nat.one_mul] at h2
  omega

theorem mulLeftStrict {a b c : Nat} (h : a < b) (hc : 0 < c) :
    c * a < c * b := by
  simpa [Nat.mul_comm] using mulRightStrict h hc

theorem powPositive (a n : Nat) (ha : 0 < a) : 0 < a ^ n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Nat.pow_succ]
    exact Nat.mul_pos ih ha

theorem powBaseMono {a b : Nat} (hab : a ≤ b) (n : Nat) :
    a ^ n ≤ b ^ n := by
  induction n with
  | zero => simp
  | succ n ih =>
    simp only [Nat.pow_succ]
    exact mulPair ih hab

theorem powExponentMono {a m n : Nat} (ha : 0 < a) (h : m ≤ n) :
    a ^ m ≤ a ^ n := by
  have hm : m + (n - m) = n := by omega
  have hk : 1 ≤ a ^ (n - m) := powPositive a (n - m) ha
  calc
    a ^ m = a ^ m * 1 := by simp
    _ ≤ a ^ m * a ^ (n - m) := Nat.mul_le_mul_left _ hk
    _ = a ^ (m + (n - m)) := by rw [Nat.pow_add]
    _ = a ^ n := by rw [hm]

theorem powPow (a m n : Nat) : a ^ (m * n) = (a ^ m) ^ n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Nat.mul_succ, Nat.pow_add, ih, Nat.pow_succ]

theorem powReflect {a b n : Nat} (hn : 0 < n)
    (h : a ^ n ≤ b ^ n) : a ≤ b := by
  refine Decidable.byContradiction fun hh => ?_
  have hb : b < a := by omega
  have ha : 0 < a := by omega
  cases n with
  | zero => omega
  | succ k =>
    have hk := powBaseMono (Nat.le_of_lt hb) k
    have hp := powPositive a k ha
    have hl : b ^ k * b < a ^ k * a :=
      Nat.lt_of_le_of_lt (Nat.mul_le_mul_right b hk) (mulLeftStrict hb hp)
    rw [Nat.pow_succ, Nat.pow_succ] at h
    exact Nat.not_lt_of_ge h hl

theorem divIdentity (v k : Nat) : k * (v / k) + v % k = v := by
  -- Alternative: exact Nat.div_add_mod v k (if that is the available spelling).
  simpa [Nat.add_comm] using Nat.mod_add_div v k

theorem quotientBound {v k n : Nat} (hk : 0 < k) (hv : v < k * n) :
    v / k < n := by
  refine Decidable.byContradiction fun hh => ?_
  have hn : n ≤ v / k := by omega
  have hp := Nat.mul_le_mul_left k hn
  have hi := divIdentity v k
  omega

/-- Uniqueness without multiplying variables inside omega. If either
    quotient exceeded the other, the corresponding base multiple would
    differ by at least k, which the two remainders cannot cancel. -/
theorem divisionUnique {v k q r : Nat} (hk : 0<k) (hr : r<k)
    (he : k*q+r=v) : q=v/k ∧ r=v%k := by
  have hd := divIdentity v k
  have hm := Nat.mod_lt v hk
  have hle : q≤v/k := by
    refine Decidable.byContradiction fun hh => ?_
    have h1 : v/k+1≤q := by omega
    have h2 := Nat.mul_le_mul_left k h1
    rw [Nat.mul_add,Nat.mul_one] at h2
    omega
  have hre : v/k≤q := by
    refine Decidable.byContradiction fun hh => ?_
    have h1 : q+1≤v/k := by omega
    have h2 := Nat.mul_le_mul_left k h1
    rw [Nat.mul_add,Nat.mul_one] at h2
    omega
  have hq : q=v/k := Nat.le_antisymm hle hre
  refine ⟨hq,?_⟩
  rw [hq] at he
  omega

theorem divisionDecreases {v k : Nat} (hv : 0 < v) (hk : 1 < k) :
    v / k < v := by
  have hpos : 0 < k := by omega
  have hprod : v < k * v := by
    simpa using (mulRightStrict hk hv)
  exact quotientBound hpos hprod

/- Division of a little-endian list. The recursive call handles the more
   significant words first. We keep high zero quotient words; zero trimming
   is a value-preserving implementation detail, not needed by the model. -/
def divWords : List Nat → List Nat × Nat
  | [] => ([], 0)
  | x :: xs =>
    let out := divWords xs
    let v := out.2 * B + x
    (v / R :: out.1, v % R)

theorem divisionStepBound {r x : Nat} (hr : r < R) (hx : x < B) :
    r * B + x < R * B := by
  have h1 : r + 1 ≤ R := hr
  calc
    r * B + x < r * B + B := by omega
    _ = (r + 1) * B := by simp [Nat.add_mul]
    _ ≤ R * B := Nat.mul_le_mul_right B h1

/-- Each recursive return gives the exact quotient/remainder split.
    The fact that every quotient word fits is a separate component. -/
theorem divWordsSpec (xs : List Nat) (h : WordsOK xs) :
    let out := divWords xs
    WordsOK out.1 ∧ out.2 < R ∧
    value xs = R * value out.1 + out.2 ∧ out.1.length = xs.length := by
  induction xs with
  | nil => simp [divWords, WordsOK, value, R]
  | cons x xs ih =>
    have hx : x < B := h x (by simp)
    have hxs : WordsOK xs := by
      intro a ha
      exact h a (by simp [ha])
    obtain ⟨hq, hr, hv, hlen⟩ := ih hxs
    let q := (divWords xs).1
    let r := (divWords xs).2
    let v := r * B + x
    have hq' : WordsOK q := hq
    have hr' : r < R := hr
    have hv' : value xs = R * value q + r := hv
    have hlen' : q.length = xs.length := hlen
    have hV : v < R * B := divisionStepBound hr' hx
    have hdiv : v / R < B := quotientBound (by decide) hV
    have hrem : v % R < R := Nat.mod_lt _ (by decide)
    have hsplit := divIdentity v R
    -- Alternate unfolding: cases hd : divWords xs with | mk q r => ...
    change WordsOK (v / R :: q) ∧ v % R < R ∧
      value (x :: xs) = R * value (v / R :: q) + v % R ∧
      (v / R :: q).length = (x :: xs).length
    refine ⟨?_, hrem, ?_, ?_⟩
    · intro a ha
      cases (List.mem_cons.mp ha) with
      | inl he => simpa [he] using hdiv
      | inr he => exact hq' a he
    · calc
        value (x :: xs) = x + B * value xs := rfl
        _ = x + B * (R * value q + r) := by rw [hv']
        _ = v + R * (B * value q) := by
          simp [v, Nat.mul_add, Nat.add_assoc, Nat.add_comm, Nat.add_left_comm,
            Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
        _ = (R * (v / R) + v % R) + R * (B * value q) := by
          rw [hsplit]
        _ = R * value (v / R :: q) + v % R := by
          simp [value, Nat.mul_add, Nat.add_assoc, Nat.add_comm,
            Nat.add_left_comm]
    · simp [hlen']

theorem quotientIsExact (xs : List Nat) (h : WordsOK xs) :
    value (divWords xs).1 = value xs / R ∧
    (divWords xs).2 = value xs % R := by
  obtain ⟨_, hr, hv, _⟩ := divWordsSpec xs h
  exact divisionUnique (show 0<R by decide) hr hv.symm

/-- The quotient decreases whenever its input was positive. This is the
    mathematical termination argument, independent of list trimming. -/
theorem quotientDecreases (xs : List Nat) (h : WordsOK xs)
    (hp : 0 < value xs) : value (divWords xs).1 < value xs := by
  rw [(quotientIsExact xs h).1]
  exact divisionDecreases hp (by decide)

theorem readAppend (a b : List Nat) :
    readDigits (a ++ b) = readDigits a * 10 ^ b.length + readDigits b := by
  induction a with
  | nil => simp [readDigits]
  | cons d ds ih =>
    simp only [List.cons_append, readDigits, List.length_append, ih]
    rw [Nat.pow_add, Nat.add_mul]
    simp [Nat.mul_assoc, Nat.add_assoc]

theorem digitsAppend {a b : List Nat} (ha : DigitsOK a) (hb : DigitsOK b) :
    DigitsOK (a ++ b) := by
  intro d hd
  cases (List.mem_append.mp hd) with
  | inl h => exact ha d h
  | inr h => exact hb d h

theorem digitSingle {n : Nat} (h : n < 10) : DigitsOK [n] := by
  intro d hd
  have he : d = n := by simpa using hd
  simpa [he] using h

theorem canonicalSingle {n : Nat} (h : n < 10) : Canonical [n] := by
  refine ⟨digitSingle h, ?_⟩
  by_cases hz : n = 0
  · left; simp [hz]
  · right; exact ⟨n, [], rfl, by omega⟩

theorem canonicalZero {a : List Nat} (h : Canonical a)
    (hr : readDigits a = 0) : a = [0] := by
  cases h.2 with
  | inl hz => exact hz
  | inr hp =>
    obtain ⟨d,ds,he,hd⟩ := hp
    rw [he] at hr
    have hh := Nat.mul_pos hd (powPositive 10 ds.length (by decide))
    simp only [readDigits] at hr
    omega

theorem canonicalAppend {a b : List Nat} (ha : Canonical a)
    (h : 0 < readDigits a) (hb : DigitsOK b) : Canonical (a ++ b) := by
  refine ⟨digitsAppend ha.1 hb, ?_⟩
  cases ha.2 with
  | inl hz =>
    have hz' : readDigits a = 0 := by simp [hz, readDigits]
    omega
  | inr hp =>
    obtain ⟨d,ds,he,hd⟩ := hp
    right
    exact ⟨d, ds ++ b, by simp [he], hd⟩

/-- Exactly k low digits, including any necessary zeros. Its caller
    establishes that no high digits are thrown away. -/
def padded : Nat → Nat → List Nat
  | 0, _ => []
  | k+1, n => padded k (n / 10) ++ [n % 10]

theorem paddedLength (k n : Nat) : (padded k n).length = k := by
  induction k generalizing n with
  | zero => rfl
  | succ k ih => simp [padded, ih]

theorem padSpec (k n : Nat) (hn : n < 10 ^ k) :
    DigitsOK (padded k n) ∧ readDigits (padded k n) = n := by
  induction k generalizing n with
  | zero =>
    have hz : n = 0 := by simp at hn; omega
    simp [padded, DigitsOK, readDigits, hz]
  | succ k ih =>
    have hbase : n < 10 * 10 ^ k := by
      simpa [Nat.pow_succ, Nat.mul_comm] using hn
    have hdiv : n / 10 < 10 ^ k := quotientBound (by decide) hbase
    obtain ⟨hD,hR⟩ := ih (n/10) hdiv
    have hmod : n % 10 < 10 := Nat.mod_lt _ (by decide)
    refine ⟨digitsAppend hD (digitSingle hmod), ?_⟩
    calc
      readDigits (padded (k+1) n)
          = readDigits (padded k (n/10)) * 10 + n % 10 := by
        simp [padded, readAppend, readDigits]
      _ = n := by rw [hR, Nat.mul_comm (n/10) 10]; exact divIdentity n 10

theorem wordsMagnitude (xs : List Nat) (h : WordsOK xs) :
    value xs < B ^ xs.length := by
  induction xs with
  | nil => decide
  | cons a xs ih =>
    have ha : a < B := h a (by simp)
    have ht : WordsOK xs := by
      intro x hx; exact h x (by simp [hx])
    have hi := ih ht
    calc
      value (a::xs) = a+B*value xs := rfl
      _ < B+B*value xs := by omega
      _ = B*(value xs+1) := by simp [Nat.mul_add, Nat.add_comm]
      _ ≤ B*B^xs.length := Nat.mul_le_mul_left _ (by omega)
      _ = B^(a::xs).length := by simp [Nat.pow_succ, Nat.mul_comm]

-- Fuel is the number of available decimal positions, not the numerical
-- value or Loom fuel. At zero positions only the number zero is valid.
def naturalDigitsFuel : Nat → Nat → List Nat
  | 0, _ => [0]
  | f+1, n =>
    if n < 10 then [n]
    else naturalDigitsFuel f (n/10) ++ [n%10]

theorem naturalDigitsFuelSpec (f n : Nat) (hf : n < 10^f) :
    Canonical (naturalDigitsFuel f n) ∧ readDigits (naturalDigitsFuel f n) = n := by
  induction f generalizing n with
  | zero =>
    have hz : n=0 := by simp at hf; omega
    exact ⟨canonicalSingle (show 0<10 by decide), by simp [naturalDigitsFuel,readDigits,hz]⟩
  | succ f ih =>
    by_cases hn : n < 10
    · simp [naturalDigitsFuel, hn, canonicalSingle hn, readDigits]
    · have hbig : n < 10*10^f := by
        simpa [Nat.pow_succ,Nat.mul_comm] using hf
      have hf' : n/10 < 10^f := quotientBound (by decide) hbig
      have hpos : 0 < n/10 := by
        have hi := divIdentity n 10
        have hm : n%10 < 10 := Nat.mod_lt _ (by decide)
        omega
      obtain ⟨hC,hR⟩ := ih (n/10) hf'
      have hmod : n % 10 < 10 := Nat.mod_lt _ (by decide)
      simp only [naturalDigitsFuel, if_neg hn]
      refine ⟨canonicalAppend hC (by rw [hR]; exact hpos) (digitSingle hmod), ?_⟩
      calc
        readDigits (naturalDigitsFuel f (n/10) ++ [n%10])
            = readDigits (naturalDigitsFuel f (n/10)) * 10 + n%10 := by
          simp [readAppend, readDigits]
        _ = n := by rw [hR, Nat.mul_comm (n/10) 10]; exact divIdentity n 10

def naturalDigits (n : Nat) : List Nat := naturalDigitsFuel 9 n

theorem naturalDigitsSpec (n : Nat) (h : n<R) :
    Canonical (naturalDigits n) ∧ readDigits (naturalDigits n) = n :=
  naturalDigitsFuelSpec 9 n (by simpa [R] using h)

/-- Emit quotient first, then exactly nine low digits. This is the
    functional equivalent of filling a C output buffer from the right. -/
def encodeFuel : Nat → List Nat → List Nat
  | 0, _ => [0]
  | f+1, xs =>
    let out := divWords xs
    if value out.1 = 0 then naturalDigits out.2
    else encodeFuel f out.1 ++ padded 9 out.2

/-- The only final group is emitted canonically. All other groups must
    occupy exactly nine decimal positions. At zero group fuel the only
    admissible value is zero. -/
theorem encodeFuelSpec (f : Nat) (xs : List Nat) (h : WordsOK xs)
    (hf : value xs < R^f) :
    Canonical (encodeFuel f xs) ∧ readDigits (encodeFuel f xs) = value xs := by
  induction f generalizing xs with
  | zero =>
    have hz : value xs=0 := by simp at hf; omega
    exact ⟨canonicalSingle (show 0<10 by decide), by simp [encodeFuel,readDigits,hz]⟩
  | succ f ih =>
    obtain ⟨hq, hr, hv, _⟩ := divWordsSpec xs h
    let q := (divWords xs).1
    let r := (divWords xs).2
    have hval : value xs = R * value q + r := hv
    have hword : WordsOK q := hq
    have hrem : r < R := hr
    change Canonical (if value q = 0 then naturalDigits r else
        encodeFuel f q ++ padded 9 r) ∧
      readDigits (if value q = 0 then naturalDigits r else
        encodeFuel f q ++ padded 9 r) = value xs
    by_cases hz : value q = 0
    · have he : value xs = r := by simpa [hz] using hval
      obtain ⟨hC,hR⟩ := naturalDigitsSpec r hrem
      simp only [if_pos hz]
      exact ⟨hC, hR.trans he.symm⟩
    · have hp : 0 < value q := by omega
      have hbig : value xs < R*R^f := by
        simpa [Nat.pow_succ,Nat.mul_comm] using hf
      have hquo : value q=value xs/R := (quotientIsExact xs h).1
      have hsmall : value q < R^f := by
        rw [hquo]; exact quotientBound (by decide) hbig
      obtain ⟨hC,hR⟩ := ih q hword hsmall
      have h9 : r < 10^9 := by simpa [R] using hrem
      obtain ⟨hD,hE⟩ := padSpec 9 r h9
      simp only [if_neg hz]
      refine ⟨canonicalAppend hC (by rw [hR]; exact hp) hD, ?_⟩
      calc
        readDigits (encodeFuel f q ++ padded 9 r)
            = value q * 10^9 + r := by
          rw [readAppend, hR, paddedLength, hE]
        _ = R * value q + r := by
          simp [R,Nat.mul_comm]
        _ = value xs := hval.symm

def decimal (xs : List Nat) : List Nat := encodeFuel (2*xs.length+1) xs

-- Two radix-10^9 groups per 32-bit word give sufficient recursion fuel.
theorem enoughGroups (xs : List Nat) (h : WordsOK xs) :
    value xs < R^(2*xs.length+1) := by
  have hw := wordsMagnitude xs h
  have hR := powBaseMono (show B≤R^2 by decide) xs.length
  have hval : value xs<R^(2*xs.length) := by
    rw [powPow]; exact Nat.lt_of_lt_of_le hw hR
  have hle : R^(2*xs.length)≤R^(2*xs.length+1) :=
    powExponentMono (by decide) (by omega)
  exact Nat.lt_of_lt_of_le hval hle

/-- Reading the produced digits returns the exact number. -/
theorem decimalReads (xs : List Nat) (h : WordsOK xs) :
    readDigits (decimal xs) = value xs :=
  (encodeFuelSpec (2*xs.length+1) xs h (enoughGroups xs h)).2

/-- Nonempty contiguous decimal digits; a leading zero occurs only for zero. -/
theorem decimalCanonical (xs : List Nat) (h : WordsOK xs) :
    Canonical (decimal xs) :=
  (encodeFuelSpec (2*xs.length+1) xs h (enoughGroups xs h)).1

theorem decimalZero (xs : List Nat) (h : WordsOK xs) (hz : value xs = 0) :
    decimal xs = [0] :=
  canonicalZero (decimalCanonical xs h) ((decimalReads xs h).trans hz)

/-- Textual equality implies numerical equality, not equality of redundant
    input lists. For example [1] and [1,0] denote the same number. -/
theorem sameTextSameValue (xs ys : List Nat) (hx : WordsOK xs)
    (hy : WordsOK ys) (he : decimal xs = decimal ys) : value xs = value ys := by
  calc
    value xs = readDigits (decimal xs) := (decimalReads xs hx).symm
    _ = readDigits (decimal ys) := congrArg readDigits he
    _ = value ys := decimalReads ys hy

-- Optional ASCII realisation of the numerical digit sequence. The core
-- proof does not presume that a particular C host uses ASCII character codes.
def asciiOf : List Nat → List Nat
  | [] => []
  | d::ds => (48+d)::asciiOf ds
def asciiDigits : List Nat → List Nat
  | [] => []
  | c::cs => (c-48)::asciiDigits cs
def asciiText (xs : List Nat) : List Nat := asciiOf (decimal xs)
def readAscii (cs : List Nat) : Nat := readDigits (asciiDigits cs)

theorem asciiRoundTrip (ds : List Nat) : asciiDigits (asciiOf ds)=ds := by
  induction ds with
  | nil => rfl
  | cons d ds ih =>
    change (48+d-48)::asciiDigits (asciiOf ds)=d::ds
    have h : 48+d-48=d := by omega
    rw [h,ih]

theorem asciiValid (ds : List Nat) (h : DigitsOK ds) :
    ∀ c ∈ asciiOf ds, 48≤c ∧ c≤57 := by
  induction ds with
  | nil => intro c hc; simp [asciiOf] at hc
  | cons d ds ih =>
    have hd : d<10 := h d (by simp)
    have ht : DigitsOK ds := by
      intro a ha; exact h a (by simp [ha])
    intro c hc
    change c∈(48+d)::asciiOf ds at hc
    cases List.mem_cons.mp hc with
    | inl hm => rw [hm]; omega
    | inr hm => exact ih ht c hm

theorem asciiRead (xs : List Nat) (h : WordsOK xs) :
    readAscii (asciiText xs)=value xs := by
  unfold readAscii asciiText
  rw [asciiRoundTrip, decimalReads xs h]

theorem allDigitsBound (ds : List Nat) (h : DigitsOK ds) :
    readDigits ds < 10 ^ ds.length := by
  induction ds with
  | nil => decide
  | cons d ds ih =>
    have hd : d < 10 := h d (by simp)
    have ht : DigitsOK ds := by
      intro a ha; exact h a (by simp [ha])
    have hlow := ih ht
    have hM : d+1 ≤ 10 := hd
    calc
      readDigits (d :: ds) = d * 10^ds.length + readDigits ds := rfl
      _ < d * 10^ds.length + 10^ds.length := by omega
      _ = (d+1)*10^ds.length := by simp [Nat.add_mul]
      _ ≤ 10*10^ds.length := Nat.mul_le_mul_right _ hM
      _ = 10^(d :: ds).length := by
        simp [Nat.pow_succ, Nat.mul_comm]

theorem headLower (ds : List Nat) (h : Canonical ds)
    (hp : 0 < readDigits ds) : 10^(ds.length-1) ≤ readDigits ds := by
  cases h.2 with
  | inl hz => simp [hz,readDigits] at hp
  | inr ht =>
    obtain ⟨d,t,he,hd⟩ := ht
    rw [he]
    have h1 : 1 ≤ d := hd
    have hh := Nat.mul_le_mul_right (10^t.length) h1
    simp only [Nat.one_mul] at hh
    simp only [List.length_cons, Nat.add_sub_cancel, readDigits]
    omega

theorem canonicalLengthUpper (ds : List Nat) (h : Canonical ds)
    (hp : 0 < readDigits ds) (k : Nat) (hu : readDigits ds < 10^k) :
    ds.length ≤ k := by
  refine Decidable.byContradiction fun hh => ?_
  have hK : k ≤ ds.length-1 := by omega
  have hP := powExponentMono (a:=10) (m:=k) (n:=ds.length-1)
                         (by decide) hK
  have hL := headLower ds h hp
  omega

theorem digitsLengthLower (ds : List Nat) (h : DigitsOK ds)
    (k : Nat) (hl : 10^k ≤ readDigits ds) : k+1 ≤ ds.length := by
  refine Decidable.byContradiction fun hh => ?_
  have hK : ds.length ≤ k := by omega
  have hP := powExponentMono (a:=10) (m:=ds.length) (n:=k) (by decide) hK
  have hU := allDigitsBound ds h
  omega

-- A separate elementary bound independent of the precision certificate.
/-- At most ten digits per word (one digit for zero), even without a
    supplied bit-width or the tight 96-bit allocation arithmetic. -/
theorem simpleLengthBound (xs : List Nat) (h : WordsOK xs) :
    (decimal xs).length ≤ max 1 (10*xs.length) := by
  have hm := wordsMagnitude xs h
  by_cases hz : value xs = 0
  · rw [decimalZero xs h hz]
    exact Nat.le_max_left _ _
  · have hp : 0 < value xs := by omega
    have ht := powBaseMono (show B ≤ 10^10 by decide) xs.length
    have hupper : value xs < 10^(10*xs.length) := by
      rw [powPow]
      omega
    have h1 : 0 < readDigits (decimal xs) := by rw [decimalReads xs h]; exact hp
    have h2 : readDigits (decimal xs) < 10^(10*xs.length) := by
      rw [decimalReads xs h]; exact hupper
    exact Nat.le_trans (canonicalLengthUpper _ (decimalCanonical xs h) h1 _ h2)
      (Nat.le_max_right _ _)

-- The large-exponent comparisons used below are proved without constructing
-- either gigantic integer. A certificate row performs only a small mantissa
-- comparison; k and e appear symbolically in the proof.
theorem lowerRow {k e m j f n s bit : Nat}
    (hk : j = k+k+bit) (he : f = e+e+s)
    (hc : n*2^s ≤ m*m*10^bit)
    (h : m*2^e ≤ 10^k) : n*2^f ≤ 10^j := by
  rw [hk,he]
  calc
    n*2^(e+e+s) = (n*2^s)*2^(e+e) := by
      rw [Nat.pow_add]
      simp [Nat.mul_assoc,Nat.mul_comm,Nat.mul_left_comm]
    _ ≤ (m*m*10^bit)*2^(e+e) := Nat.mul_le_mul_right _ hc
    _ = (m*2^e)*(m*2^e)*10^bit := by
      rw [Nat.pow_add]
      simp [Nat.mul_assoc,Nat.mul_comm,Nat.mul_left_comm]
    _ ≤ (10^k)*(10^k)*10^bit := Nat.mul_le_mul_right _ (mulPair h h)
    _ = 10^(k+k+bit) := by rw [Nat.pow_add,Nat.pow_add]

theorem upperRow {k e m j f n s bit : Nat}
    (hk : j = k+k+bit) (he : f = e+e+s)
    (hc : m*m*10^bit ≤ n*2^s)
    (h : 10^k ≤ m*2^e) : 10^j ≤ n*2^f := by
  rw [hk,he]
  calc
    10^(k+k+bit) = (10^k)*(10^k)*10^bit := by rw [Nat.pow_add,Nat.pow_add]
    _ ≤ (m*2^e)*(m*2^e)*10^bit := Nat.mul_le_mul_right _ (mulPair h h)
    _ = (m*m*10^bit)*2^(e+e) := by
      rw [Nat.pow_add]
      simp [Nat.mul_assoc,Nat.mul_comm,Nat.mul_left_comm]
    _ ≤ (n*2^s)*2^(e+e) := Nat.mul_le_mul_right _ hc
    _ = n*2^(e+e+s) := by
      rw [Nat.pow_add 2 (e+e) s]
      ac_rfl

theorem lowerClose {k m e s target : Nat} (he : target = e+s)
    (hc : 2^s ≤ m) (h : m*2^e ≤ 10^k) : 2^target ≤ 10^k := by
  rw [he, Nat.pow_add]
  calc
    2^e * 2^s ≤ 2^e*m := Nat.mul_le_mul_left _ hc
    _ = m*2^e := Nat.mul_comm _ _
    _ ≤ 10^k := h

theorem upperClose {k m e s target : Nat} (he : target = e+s)
    (hc : m ≤ 2^s) (h : 10^k ≤ m*2^e) : 10^k ≤ 2^target := by
  rw [he,Nat.pow_add]
  calc
    10^k ≤ m*2^e := h
    _ ≤ 2^s*2^e := Nat.mul_le_mul_right _ hc
    _ = 2^e*2^s := Nat.mul_comm _ _

-- GENERATED CERTIFICATE ROWS FOLLOW (small arithmetic premises only).
-- 95 fixed mantissa interval steps for k=23850053418134191015272426711.
theorem rationalUpperPower : 2^S ≤ 10^Q := by
  have z0 : 1*2^0 ≤ 10^0 := by decide
  have z1 : 10*2^0 ≤ 10^1 :=
    lowerRow (k:=0) (e:=0) (m:=1) (j:=1) (f:=0) (n:=10) (s:=0) (bit:=1)
      (by decide) (by decide) (by decide) z0
  have z2 : 100*2^0 ≤ 10^2 :=
    lowerRow (k:=1) (e:=0) (m:=10) (j:=2) (f:=0) (n:=100) (s:=0) (bit:=0)
      (by decide) (by decide) (by decide) z1
  have z3 : 10000*2^0 ≤ 10^4 :=
    lowerRow (k:=2) (e:=0) (m:=100) (j:=4) (f:=0) (n:=10000) (s:=0) (bit:=0)
      (by decide) (by decide) (by decide) z2
  have z4 : 1000000000*2^0 ≤ 10^9 :=
    lowerRow (k:=4) (e:=0) (m:=10000) (j:=9) (f:=0) (n:=1000000000) (s:=0) (bit:=1)
      (by decide) (by decide) (by decide) z3
  have z5 : 10000000000000000000*2^0 ≤ 10^19 :=
    lowerRow (k:=9) (e:=0) (m:=1000000000) (j:=19) (f:=0) (n:=10000000000000000000) (s:=0) (bit:=1)
      (by decide) (by decide) (by decide) z4
  have z6 : 100000000000000000000000000000000000000*2^0 ≤ 10^38 :=
    lowerRow (k:=19) (e:=0) (m:=10000000000000000000) (j:=38) (f:=0) (n:=100000000000000000000000000000000000000) (s:=0) (bit:=0)
      (by decide) (by decide) (by decide) z5
  have z7 : 100000000000000000000000000000000000000000000000000000000000000000000000000000*2^0 ≤ 10^77 :=
    lowerRow (k:=38) (e:=0) (m:=100000000000000000000000000000000000000) (j:=77) (f:=0) (n:=100000000000000000000000000000000000000000000000000000000000000000000000000000) (s:=0) (bit:=1)
      (by decide) (by decide) (by decide) z6
  have z8 : 86361685550944446253863518628003995711160003644362813850237034701685918031624*2^256 ≤ 10^154 :=
    lowerRow (k:=77) (e:=0) (m:=100000000000000000000000000000000000000000000000000000000000000000000000000000) (j:=154) (f:=256) (n:=86361685550944446253863518628003995711160003644362813850237034701685918031624) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z7
  have z9 : 64411487695971333082270365033688525052048133144396563358430757099322932362692*2^768 ≤ 10^308 :=
    lowerRow (k:=154) (e:=256) (m:=86361685550944446253863518628003995711160003644362813850237034701685918031624) (j:=308) (f:=768) (n:=64411487695971333082270365033688525052048133144396563358430757099322932362692) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z8
  have z10 : 71660158729932030402533259877244505981782093226427349553549670059257483782445*2^1791 ≤ 10^616 :=
    lowerRow (k:=308) (e:=768) (m:=64411487695971333082270365033688525052048133144396563358430757099322932362692) (j:=616) (f:=1791) (n:=71660158729932030402533259877244505981782093226427349553549670059257483782445) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z9
  have z11 : 110870664460386669401148107528716844199483478539697735775314489588277341473529*2^3840 ≤ 10^1233 :=
    lowerRow (k:=616) (e:=1791) (m:=71660158729932030402533259877244505981782093226427349553549670059257483782445) (j:=1233) (f:=3840) (n:=110870664460386669401148107528716844199483478539697735775314489588277341473529) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z10
  have z12 : 106158411328899484572547001726767795690825610431525011336601296406822710993843*2^7936 ≤ 10^2466 :=
    lowerRow (k:=1233) (e:=3840) (m:=110870664460386669401148107528716844199483478539697735775314489588277341473529) (j:=2466) (f:=7936) (n:=106158411328899484572547001726767795690825610431525011336601296406822710993843) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z11
  have z13 : 97326236793074198699620469155227135818513805313336109172385403494419397476688*2^16128 ≤ 10^4932 :=
    lowerRow (k:=2466) (e:=7936) (m:=106158411328899484572547001726767795690825610431525011336601296406822710993843) (j:=4932) (f:=16128) (n:=97326236793074198699620469155227135818513805313336109172385403494419397476688) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z12
  have z14 : 81805211657316660803421954788312397173494131206886491501229925677157756193114*2^32512 ≤ 10^9864 :=
    lowerRow (k:=4932) (e:=16128) (m:=97326236793074198699620469155227135818513805313336109172385403494419397476688) (j:=9864) (f:=32512) (n:=81805211657316660803421954788312397173494131206886491501229925677157756193114) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z13
  have z15 : 115588080297660334420021218198705283223484801630471920081689650301144407336813*2^65279 ≤ 10^19728 :=
    lowerRow (k:=9864) (e:=32512) (m:=81805211657316660803421954788312397173494131206886491501229925677157756193114) (j:=19728) (f:=65279) (n:=115588080297660334420021218198705283223484801630471920081689650301144407336813) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z14
  have z16 : 115384430792295137342208177212548468357107466270996927019389459801420900619061*2^130814 ≤ 10^39456 :=
    lowerRow (k:=19728) (e:=65279) (m:=115588080297660334420021218198705283223484801630471920081689650301144407336813) (j:=39456) (f:=130814) (n:=115384430792295137342208177212548468357107466270996927019389459801420900619061) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z15
  have z17 : 71861379720292006967133898687740226597473511857886573584466737617379825781650*2^261888 ≤ 10^78913 :=
    lowerRow (k:=39456) (e:=130814) (m:=115384430792295137342208177212548468357107466270996927019389459801420900619061) (j:=78913) (f:=261888) (n:=71861379720292006967133898687740226597473511857886573584466737617379825781650) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z16
  have z18 : 89195348824223128218557580141572827536515707308215788989600241230879290275311*2^524031 ≤ 10^157826 :=
    lowerRow (k:=78913) (e:=261888) (m:=71861379720292006967133898687740226597473511857886573584466737617379825781650) (j:=157826) (f:=524031) (n:=89195348824223128218557580141572827536515707308215788989600241230879290275311) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z17
  have z19 : 68707718327539525362768540491761432737459274923792345281985341911195074339077*2^1048318 ≤ 10^315652 :=
    lowerRow (k:=157826) (e:=524031) (m:=89195348824223128218557580141572827536515707308215788989600241230879290275311) (j:=315652) (f:=1048318) (n:=68707718327539525362768540491761432737459274923792345281985341911195074339077) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z18
  have z20 : 101922993808785156848832917295430458937502457576363135163699612306688864344831*2^2096894 ≤ 10^631305 :=
    lowerRow (k:=315652) (e:=1048318) (m:=68707718327539525362768540491761432737459274923792345281985341911195074339077) (j:=631305) (f:=2096894) (n:=101922993808785156848832917295430458937502457576363135163699612306688864344831) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z19
  have z21 : 112143851270085641551229055213857268340473390998425753760254396119622973045831*2^4194047 ≤ 10^1262611 :=
    lowerRow (k:=631305) (e:=2096894) (m:=101922993808785156848832917295430458937502457576363135163699612306688864344831) (j:=1262611) (f:=4194047) (n:=112143851270085641551229055213857268340473390998425753760254396119622973045831) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z20
  have z22 : 108610557599595984897538210090684292596266396189464857937204593026313269812946*2^8388350 ≤ 10^2525222 :=
    lowerRow (k:=1262611) (e:=4194047) (m:=112143851270085641551229055213857268340473390998425753760254396119622973045831) (j:=2525222) (f:=8388350) (n:=108610557599595984897538210090684292596266396189464857937204593026313269812946) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z21
  have z23 : 63671519465368575064696294798897951506094895996034008546077392138380318319689*2^16776960 ≤ 10^5050445 :=
    lowerRow (k:=2525222) (e:=8388350) (m:=108610557599595984897538210090684292596266396189464857937204593026313269812946) (j:=5050445) (f:=16776960) (n:=63671519465368575064696294798897951506094895996034008546077392138380318319689) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z22
  have z24 : 70023132283588003709754590115084633968137277715965245585019359370546157112160*2^33554175 ≤ 10^10100890 :=
    lowerRow (k:=5050445) (e:=16776960) (m:=63671519465368575064696294798897951506094895996034008546077392138380318319689) (j:=10100890) (f:=33554175) (n:=70023132283588003709754590115084633968137277715965245585019359370546157112160) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z23
  have z25 : 105862997358041942907105733003420191144853878888491907984940163755969694280696*2^67108608 ≤ 10^20201781 :=
    lowerRow (k:=10100890) (e:=33554175) (m:=70023132283588003709754590115084633968137277715965245585019359370546157112160) (j:=20201781) (f:=67108608) (n:=105862997358041942907105733003420191144853878888491907984940163755969694280696) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z24
  have z26 : 96785318266950619397842248297654983777083257837120530073304887126468926840123*2^134217472 ≤ 10^40403562 :=
    lowerRow (k:=20201781) (e:=67108608) (m:=105862997358041942907105733003420191144853878888491907984940163755969694280696) (j:=40403562) (f:=134217472) (n:=96785318266950619397842248297654983777083257837120530073304887126468926840123) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z25
  have z27 : 80898426600079893473663135758045395039216988473836583233232763668694220806745*2^268435200 ≤ 10^80807124 :=
    lowerRow (k:=40403562) (e:=134217472) (m:=96785318266950619397842248297654983777083257837120530073304887126468926840123) (j:=80807124) (f:=268435200) (n:=80898426600079893473663135758045395039216988473836583233232763668694220806745) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z26
  have z28 : 113039767560552954323370163432486333936591770242521384907035991915922175184488*2^536870655 ≤ 10^161614248 :=
    lowerRow (k:=80807124) (e:=268435200) (m:=80898426600079893473663135758045395039216988473836583233232763668694220806745) (j:=161614248) (f:=536870655) (n:=113039767560552954323370163432486333936591770242521384907035991915922175184488) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z27
  have z29 : 110352867232193361710089224503139400965123667064250576575375064465433808184286*2^1073741566 ≤ 10^323228496 :=
    lowerRow (k:=161614248) (e:=536870655) (m:=113039767560552954323370163432486333936591770242521384907035991915922175184488) (j:=323228496) (f:=1073741566) (n:=110352867232193361710089224503139400965123667064250576575375064465433808184286) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z28
  have z30 : 65730717155295867360885899976716416402175189007803071375168548355836131828233*2^2147483392 ≤ 10^646456993 :=
    lowerRow (k:=323228496) (e:=1073741566) (m:=110352867232193361710089224503139400965123667064250576575375064465433808184286) (j:=646456993) (f:=2147483392) (n:=65730717155295867360885899976716416402175189007803071375168548355836131828233) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z29
  have z31 : 74625601907822467537889537883832469673583573231406151792944053160219413289618*2^4294967039 ≤ 10^1292913986 :=
    lowerRow (k:=646456993) (e:=2147483392) (m:=65730717155295867360885899976716416402175189007803071375168548355836131828233) (j:=1292913986) (f:=4294967039) (n:=74625601907822467537889537883832469673583573231406151792944053160219413289618) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z30
  have z32 : 96189307866984868285223166959100481715691674735232391523454933349797115424365*2^8589934333 ≤ 10^2585827972 :=
    lowerRow (k:=1292913986) (e:=4294967039) (m:=74625601907822467537889537883832469673583573231406151792944053160219413289618) (j:=2585827972) (f:=8589934333) (n:=96189307866984868285223166959100481715691674735232391523454933349797115424365) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z31
  have z33 : 99881423343252033028539324010872971421975667203586362612433834319597404297782*2^17179868925 ≤ 10^5171655945 :=
    lowerRow (k:=2585827972) (e:=8589934333) (m:=96189307866984868285223166959100481715691674735232391523454933349797115424365) (j:=5171655945) (f:=17179868925) (n:=99881423343252033028539324010872971421975667203586362612433834319597404297782) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z32
  have z34 : 107696246725321205918996520636666708445888740707202524075188265184847983127827*2^34359738109 ≤ 10^10343311891 :=
    lowerRow (k:=5171655945) (e:=17179868925) (m:=99881423343252033028539324010872971421975667203586362612433834319597404297782) (j:=10343311891) (f:=34359738109) (n:=107696246725321205918996520636666708445888740707202524075188265184847983127827) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z33
  have z35 : 62604026077669583445742524302317139308263148420928978546139725192309415538420*2^68719476478 ≤ 10^20686623783 :=
    lowerRow (k:=10343311891) (e:=34359738109) (m:=107696246725321205918996520636666708445888740707202524075188265184847983127827) (j:=20686623783) (f:=68719476478) (n:=62604026077669583445742524302317139308263148420928978546139725192309415538420) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z34
  have z36 : 84618563041491355070874140433802169658388732039480750086198506748251603356098*2^137438953214 ≤ 10^41373247567 :=
    lowerRow (k:=20686623783) (e:=68719476478) (m:=62604026077669583445742524302317139308263148420928978546139725192309415538420) (j:=41373247567) (f:=137438953214) (n:=84618563041491355070874140433802169658388732039480750086198506748251603356098) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z35
  have z37 : 77296960206536543663875273308358373203918293509599026718458823627715140905490*2^274877906687 ≤ 10^82746495135 :=
    lowerRow (k:=41373247567) (e:=137438953214) (m:=84618563041491355070874140433802169658388732039480750086198506748251603356098) (j:=82746495135) (f:=274877906687) (n:=77296960206536543663875273308358373203918293509599026718458823627715140905490) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z36
  have z38 : 103199106200173732484225964033972228431097898940223979008057900748881343720428*2^549755813629 ≤ 10^165492990270 :=
    lowerRow (k:=82746495135) (e:=274877906687) (m:=77296960206536543663875273308358373203918293509599026718458823627715140905490) (j:=165492990270) (f:=549755813629) (n:=103199106200173732484225964033972228431097898940223979008057900748881343720428) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z37
  have z39 : 114969593245349206752313980593787183988190765023668282325305494821785443475308*2^1099511627517 ≤ 10^330985980541 :=
    lowerRow (k:=165492990270) (e:=549755813629) (m:=103199106200173732484225964033972228431097898940223979008057900748881343720428) (j:=330985980541) (f:=1099511627517) (n:=114969593245349206752313980593787183988190765023668282325305494821785443475308) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z38
  have z40 : 71345587261528638518986097839942984246575929858602207775634453266181592700832*2^2199023255294 ≤ 10^661971961083 :=
    lowerRow (k:=330985980541) (e:=1099511627517) (m:=114969593245349206752313980593787183988190765023668282325305494821785443475308) (j:=661971961083) (f:=2199023255294) (n:=71345587261528638518986097839942984246575929858602207775634453266181592700832) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z39
  have z41 : 109899407965168367034433509593940110917106254793680162977129707111427858802403*2^4398046510846 ≤ 10^1323943922167 :=
    lowerRow (k:=661971961083) (e:=2199023255294) (m:=71345587261528638518986097839942984246575929858602207775634453266181592700832) (j:=1323943922167) (f:=4398046510846) (n:=109899407965168367034433509593940110917106254793680162977129707111427858802403) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z40
  have z42 : 65191628971846607210431216197423474659063098642187796910711408310359914853838*2^8796093021952 ≤ 10^2647887844335 :=
    lowerRow (k:=1323943922167) (e:=4398046510846) (m:=109899407965168367034433509593940110917106254793680162977129707111427858802403) (j:=2647887844335) (f:=8796093021952) (n:=65191628971846607210431216197423474659063098642187796910711408310359914853838) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z41
  have z43 : 73406542985723820473616777415294014378694255797026399932484464387674561961324*2^17592186044159 ≤ 10^5295775688670 :=
    lowerRow (k:=2647887844335) (e:=8796093021952) (m:=65191628971846607210431216197423474659063098642187796910711408310359914853838) (j:=5295775688670) (f:=17592186044159) (n:=73406542985723820473616777415294014378694255797026399932484464387674561961324) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z42
  have z44 : 93072343518582375625897159108480362859152072654875016803369440597959469560901*2^35184372088573 ≤ 10^10591551377340 :=
    lowerRow (k:=5295775688670) (e:=17592186044159) (m:=73406542985723820473616777415294014378694255797026399932484464387674561961324) (j:=10591551377340) (f:=35184372088573) (n:=93072343518582375625897159108480362859152072654875016803369440597959469560901) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z43
  have z45 : 93513093004644574440898548142864711163553549882542517739333853565203679304929*2^70368744177405 ≤ 10^21183102754681 :=
    lowerRow (k:=10591551377340) (e:=35184372088573) (m:=93072343518582375625897159108480362859152072654875016803369440597959469560901) (j:=21183102754681) (f:=70368744177405) (n:=93513093004644574440898548142864711163553549882542517739333853565203679304929) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z44
  have z46 : 94400863445138111262675750675163816325424940247933722935428267385097415768739*2^140737488355069 ≤ 10^42366205509363 :=
    lowerRow (k:=21183102754681) (e:=70368744177405) (m:=93513093004644574440898548142864711163553549882542517739333853565203679304929) (j:=42366205509363) (f:=140737488355069) (n:=94400863445138111262675750675163816325424940247933722935428267385097415768739) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z45
  have z47 : 96201768595385462171563367174431735494589779038313224192666489339484196482556*2^281474976710397 ≤ 10^84732411018727 :=
    lowerRow (k:=42366205509363) (e:=140737488355069) (m:=94400863445138111262675750675163816325424940247933722935428267385097415768739) (j:=84732411018727) (f:=281474976710397) (n:=96201768595385462171563367174431735494589779038313224192666489339484196482556) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z46
  have z48 : 99907303057555984178329418443772618909593952725364494396418936013377892243731*2^562949953421053 ≤ 10^169464822037455 :=
    lowerRow (k:=84732411018727) (e:=281474976710397) (m:=96201768595385462171563367174431735494589779038313224192666489339484196482556) (j:=169464822037455) (f:=562949953421053) (n:=99907303057555984178329418443772618909593952725364494396418936013377892243731) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z47
  have z49 : 107752063094065169413565478211386008826319351706370140973086061129945836913024*2^1125899906842365 ≤ 10^338929644074911 :=
    lowerRow (k:=169464822037455) (e:=562949953421053) (m:=99907303057555984178329418443772618909593952725364494396418936013377892243731) (j:=338929644074911) (f:=1125899906842365) (n:=107752063094065169413565478211386008826319351706370140973086061129945836913024) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z48
  have z50 : 62668935209120999893183704750813646407623584105258382090212181170875736263701*2^2251799813684990 ≤ 10^677859288149823 :=
    lowerRow (k:=338929644074911) (e:=1125899906842365) (m:=107752063094065169413565478211386008826319351706370140973086061129945836913024) (j:=677859288149823) (f:=2251799813684990) (n:=62668935209120999893183704750813646407623584105258382090212181170875736263701) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z49
  have z51 : 84794122511163053703127104364137777746441268792049473592251907533726749116320*2^4503599627370238 ≤ 10^1355718576299647 :=
    lowerRow (k:=677859288149823) (e:=2251799813684990) (m:=62668935209120999893183704750813646407623584105258382090212181170875736263701) (j:=1355718576299647) (f:=4503599627370238) (n:=84794122511163053703127104364137777746441268792049473592251907533726749116320) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z50
  have z52 : 77618031376285518677454074437311073173902321211234287718019367186979751675929*2^9007199254740735 ≤ 10^2711437152599295 :=
    lowerRow (k:=1355718576299647) (e:=4503599627370238) (m:=84794122511163053703127104364137777746441268792049473592251907533726749116320) (j:=2711437152599295) (f:=9007199254740735) (n:=77618031376285518677454074437311073173902321211234287718019367186979751675929) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z51
  have z53 : 104058210442730572833505895944589454934910885504876915001476656847111311706072*2^18014398509481725 ≤ 10^5422874305198590 :=
    lowerRow (k:=2711437152599295) (e:=9007199254740735) (m:=77618031376285518677454074437311073173902321211234287718019367186979751675929) (j:=5422874305198590) (f:=18014398509481725) (n:=104058210442730572833505895944589454934910885504876915001476656847111311706072) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z52
  have z54 : 58445870697346168459365779331495959958188002244288777347723301386513586793793*2^36028797018963710 ≤ 10^10845748610397181 :=
    lowerRow (k:=5422874305198590) (e:=18014398509481725) (m:=104058210442730572833505895944589454934910885504876915001476656847111311706072) (j:=10845748610397181) (f:=36028797018963710) (n:=58445870697346168459365779331495959958188002244288777347723301386513586793793) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z53
  have z55 : 73751147942627815547354032987881038623746120349768881726573592348974156699071*2^72057594037927678 ≤ 10^21691497220794363 :=
    lowerRow (k:=10845748610397181) (e:=36028797018963710) (m:=58445870697346168459365779331495959958188002244288777347723301386513586793793) (j:=21691497220794363) (f:=72057594037927678) (n:=73751147942627815547354032987881038623746120349768881726573592348974156699071) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z54
  have z56 : 58717653540515783380105542249391095396181604912563489330012794800428990969894*2^144115188075855615 ≤ 10^43382994441588727 :=
    lowerRow (k:=21691497220794363) (e:=72057594037927678) (m:=73751147942627815547354032987881038623746120349768881726573592348974156699071) (j:=43382994441588727) (f:=144115188075855615) (n:=58717653540515783380105542249391095396181604912563489330012794800428990969894) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z55
  have z57 : 74438652502371008037987227299851311238584357253890089451457485738727141013554*2^288230376151711488 ≤ 10^86765988883177455 :=
    lowerRow (k:=43382994441588727) (e:=144115188075855615) (m:=58717653540515783380105542249391095396181604912563489330012794800428990969894) (j:=86765988883177455) (f:=288230376151711488) (n:=74438652502371008037987227299851311238584357253890089451457485738727141013554) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z56
  have z58 : 95707971466206464360455457836416736879613287291392896612715613302061320376642*2^576460752303423231 ≤ 10^173531977766354910 :=
    lowerRow (k:=86765988883177455) (e:=288230376151711488) (m:=74438652502371008037987227299851311238584357253890089451457485738727141013554) (j:=173531977766354910) (f:=576460752303423231) (n:=95707971466206464360455457836416736879613287291392896612715613302061320376642) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z57
  have z59 : 79107440434922233466933741807396925668209769701761447551000292746976988198034*2^1152921504606846718 ≤ 10^347063955532709820 :=
    lowerRow (k:=173531977766354910) (e:=576460752303423231) (m:=95707971466206464360455457836416736879613287291392896612715613302061320376642) (j:=347063955532709820) (f:=1152921504606846718) (n:=79107440434922233466933741807396925668209769701761447551000292746976988198034) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z58
  have z60 : 67556289611233802255734409662192783685122345196861816847155919303040174879720*2^2305843009213693695 ≤ 10^694127911065419641 :=
    lowerRow (k:=347063955532709820) (e:=1152921504606846718) (m:=79107440434922233466933741807396925668209769701761447551000292746976988198034) (j:=694127911065419641) (f:=2305843009213693695) (n:=67556289611233802255734409662192783685122345196861816847155919303040174879720) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z59
  have z61 : 98535493575110920948788517387261022127710047811215595743669502642960081967071*2^4611686018427387648 ≤ 10^1388255822130839283 :=
    lowerRow (k:=694127911065419641) (e:=2305843009213693695) (m:=67556289611233802255734409662192783685122345196861816847155919303040174879720) (j:=1388255822130839283) (f:=4611686018427387648) (n:=98535493575110920948788517387261022127710047811215595743669502642960081967071) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z60
  have z62 : 83850663357421638448654671929391840442318131583002889628935600115948790564764*2^9223372036854775552 ≤ 10^2776511644261678566 :=
    lowerRow (k:=1388255822130839283) (e:=4611686018427387648) (m:=98535493575110920948788517387261022127710047811215595743669502642960081967071) (j:=2776511644261678566) (f:=9223372036854775552) (n:=83850663357421638448654671929391840442318131583002889628935600115948790564764) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z61
  have z63 : 60720328925663776488010888303558219358288203701035477337896967795236690395401*2^18446744073709551360 ≤ 10^5553023288523357132 :=
    lowerRow (k:=2776511644261678566) (e:=9223372036854775552) (m:=83850663357421638448654671929391840442318131583002889628935600115948790564764) (j:=5553023288523357132) (f:=18446744073709551360) (n:=60720328925663776488010888303558219358288203701035477337896967795236690395401) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z62
  have z64 : 63682387443314372836407971689057003344198937983373776692211526960114175575689*2^36893488147419102975 ≤ 10^11106046577046714264 :=
    lowerRow (k:=5553023288523357132) (e:=18446744073709551360) (m:=60720328925663776488010888303558219358288203701035477337896967795236690395401) (j:=11106046577046714264) (f:=36893488147419102975) (n:=63682387443314372836407971689057003344198937983373776692211526960114175575689) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z63
  have z65 : 87558798213079041968774738520491083088781620152169651754578719357121812958991*2^73786976294838206208 ≤ 10^22212093154093428529 :=
    lowerRow (k:=11106046577046714264) (e:=36893488147419102975) (m:=63682387443314372836407971689057003344198937983373776692211526960114175575689) (j:=22212093154093428529) (f:=73786976294838206208) (n:=87558798213079041968774738520491083088781620152169651754578719357121812958991) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z64
  have z66 : 66209558830967226357919659101920174143989032302367345454465469065281210909290*2^147573952589676412672 ≤ 10^44424186308186857058 :=
    lowerRow (k:=22212093154093428529) (e:=73786976294838206208) (m:=87558798213079041968774738520491083088781620152169651754578719357121812958991) (j:=44424186308186857058) (f:=147573952589676412672) (n:=66209558830967226357919659101920174143989032302367345454465469065281210909290) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z65
  have z67 : 75716842307023129307211099496009779729347003316956452408132574220666862650769*2^295147905179352825599 ≤ 10^88848372616373714116 :=
    lowerRow (k:=44424186308186857058) (e:=147573952589676412672) (m:=66209558830967226357919659101920174143989032302367345454465469065281210909290) (j:=88848372616373714116) (f:=295147905179352825599) (n:=75716842307023129307211099496009779729347003316956452408132574220666862650769) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z66
  have z68 : 99023003155193554792143814653591854783132105504995620785595706342117871818491*2^590295810358705651453 ≤ 10^177696745232747428232 :=
    lowerRow (k:=88848372616373714116) (e:=295147905179352825599) (m:=75716842307023129307211099496009779729347003316956452408132574220666862650769) (j:=177696745232747428232) (f:=590295810358705651453) (n:=99023003155193554792143814653591854783132105504995620785595706342117871818491) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z67
  have z69 : 105853033856407941786670069655208582041423477121353927661637464909827754827566*2^1180591620717411303165 ≤ 10^355393490465494856465 :=
    lowerRow (k:=177696745232747428232) (e:=590295810358705651453) (m:=99023003155193554792143814653591854783132105504995620785595706342117871818491) (j:=355393490465494856465) (f:=1180591620717411303165) (n:=105853033856407941786670069655208582041423477121353927661637464909827754827566) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z68
  have z70 : 60479438029880466212573644307637055994743364237739488559659255888296804494694*2^2361183241434822606590 ≤ 10^710786980930989712931 :=
    lowerRow (k:=355393490465494856465) (e:=1180591620717411303165) (m:=105853033856407941786670069655208582041423477121353927661637464909827754827566) (j:=710786980930989712931) (f:=2361183241434822606590) (n:=60479438029880466212573644307637055994743364237739488559659255888296804494694) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z69
  have z71 : 78972632079242429361241172376563418138958642650761152023151639983558528452790*2^4722366482869645213438 ≤ 10^1421573961861979425863 :=
    lowerRow (k:=710786980930989712931) (e:=2361183241434822606590) (m:=60479438029880466212573644307637055994743364237739488559659255888296804494694) (j:=1421573961861979425863) (f:=4722366482869645213438) (n:=78972632079242429361241172376563418138958642650761152023151639983558528452790) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z70
  have z72 : 67326238115685358762994409166953853016329946179198946353166342105701533472539*2^9444732965739290427135 ≤ 10^2843147923723958851727 :=
    lowerRow (k:=1421573961861979425863) (e:=4722366482869645213438) (m:=78972632079242429361241172376563418138958642650761152023151639983558528452790) (j:=2843147923723958851727) (f:=9444732965739290427135) (n:=67326238115685358762994409166953853016329946179198946353166342105701533472539) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z71
  have z73 : 97865544370650669980761810074972655336517827321619242453493608171774577185805*2^18889465931478580854528 ≤ 10^5686295847447917703455 :=
    lowerRow (k:=2843147923723958851727) (e:=9444732965739290427135) (m:=67326238115685358762994409166953853016329946179198946353166342105701533472539) (j:=5686295847447917703455) (f:=18889465931478580854528) (n:=97865544370650669980761810074972655336517827321619242453493608171774577185805) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z72
  have z74 : 82714327360778036955233981724693054097022800337098740119348428437080048481027*2^37778931862957161709312 ≤ 10^11372591694895835406910 :=
    lowerRow (k:=5686295847447917703455) (e:=18889465931478580854528) (m:=97865544370650669980761810074972655336517827321619242453493608171774577185805) (j:=11372591694895835406910) (f:=37778931862957161709312) (n:=82714327360778036955233981724693054097022800337098740119348428437080048481027) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z73
  have z75 : 59085728531281216263002309670656345550412012256996449248781997925952000526087*2^75557863725914323418880 ≤ 10^22745183389791670813820 :=
    lowerRow (k:=11372591694895835406910) (e:=37778931862957161709312) (m:=82714327360778036955233981724693054097022800337098740119348428437080048481027) (j:=22745183389791670813820) (f:=75557863725914323418880) (n:=59085728531281216263002309670656345550412012256996449248781997925952000526087) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z74
  have z76 : 60299858808440576886228929304988727540768667559366180280767317626814843385247*2^151115727451828646838015 ≤ 10^45490366779583341627640 :=
    lowerRow (k:=22745183389791670813820) (e:=75557863725914323418880) (m:=59085728531281216263002309670656345550412012256996449248781997925952000526087) (j:=45490366779583341627640) (f:=151115727451828646838015) (n:=60299858808440576886228929304988727540768667559366180280767317626814843385247) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z75
  have z77 : 78504347668900925168868812709859054228673552698741322771635172456266449075989*2^302231454903657293676288 ≤ 10^90980733559166683255281 :=
    lowerRow (k:=45490366779583341627640) (e:=151115727451828646838015) (m:=60299858808440576886228929304988727540768667559366180280767317626814843385247) (j:=90980733559166683255281) (f:=302231454903657293676288) (n:=78504347668900925168868812709859054228673552698741322771635172456266449075989) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z76
  have z78 : 106448249505002424346471028417011236258563739582886496397019376946112964203130*2^604462909807314587352831 ≤ 10^181961467118333366510562 :=
    lowerRow (k:=90980733559166683255281) (e:=302231454903657293676288) (m:=78504347668900925168868812709859054228673552698741322771635172456266449075989) (j:=181961467118333366510562) (f:=604462909807314587352831) (n:=106448249505002424346471028417011236258563739582886496397019376946112964203130) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z77
  have z79 : 97858410685170928783390185278207324815197896930044944912946840701815452072480*2^1208925819614629174705918 ≤ 10^363922934236666733021124 :=
    lowerRow (k:=181961467118333366510562) (e:=604462909807314587352831) (m:=106448249505002424346471028417011236258563739582886496397019376946112964203130) (j:=363922934236666733021124) (f:=1208925819614629174705918) (n:=97858410685170928783390185278207324815197896930044944912946840701815452072480) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z78
  have z80 : 103377836570089299393373942052143796730210817590164592556777202091429945795897*2^2417851639229258349412095 ≤ 10^727845868473333466042249 :=
    lowerRow (k:=363922934236666733021124) (e:=1208925819614629174705918) (m:=97858410685170928783390185278207324815197896930044944912946840701815452072480) (j:=727845868473333466042249) (f:=2417851639229258349412095) (n:=103377836570089299393373942052143796730210817590164592556777202091429945795897) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z79
  have z81 : 92294535527458222913018178743142720538392339168068107764429927621540790772599*2^4835703278458516698824446 ≤ 10^1455691736946666932084498 :=
    lowerRow (k:=727845868473333466042249) (e:=2417851639229258349412095) (m:=103377836570089299393373942052143796730210817590164592556777202091429945795897) (j:=1455691736946666932084498) (f:=4835703278458516698824446) (n:=92294535527458222913018178743142720538392339168068107764429927621540790772599) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z80
  have z82 : 91956641256068537550551019739156679272503566014541596164024259698829157743188*2^9671406556917033397649151 ≤ 10^2911383473893333864168997 :=
    lowerRow (k:=1455691736946666932084498) (e:=4835703278458516698824446) (m:=92294535527458222913018178743142720538392339168068107764429927621540790772599) (j:=2911383473893333864168997) (f:=9671406556917033397649151) (n:=91956641256068537550551019739156679272503566014541596164024259698829157743188) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z81
  have z83 : 73027647456698382635412121083349945886620084624482628075077690771995650415586*2^19342813113834066795298558 ≤ 10^5822766947786667728337994 :=
    lowerRow (k:=2911383473893333864168997) (e:=9671406556917033397649151) (m:=91956641256068537550551019739156679272503566014541596164024259698829157743188) (j:=5822766947786667728337994) (f:=19342813113834066795298558) (n:=73027647456698382635412121083349945886620084624482628075077690771995650415586) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z82
  have z84 : 115142522433673159043275197523106618834312326535188207786814340055025324139096*2^38685626227668133590597374 ≤ 10^11645533895573335456675989 :=
    lowerRow (k:=5822766947786667728337994) (e:=19342813113834066795298558) (m:=73027647456698382635412121083349945886620084624482628075077690771995650415586) (j:=11645533895573335456675989) (f:=38685626227668133590597374) (n:=115142522433673159043275197523106618834312326535188207786814340055025324139096) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z83
  have z85 : 71560374718350951559725115325935411453992209970705257542095645564920089486763*2^77371252455336267181195008 ≤ 10^23291067791146670913351979 :=
    lowerRow (k:=11645533895573335456675989) (e:=38685626227668133590597374) (m:=115142522433673159043275197523106618834312326535188207786814340055025324139096) (j:=23291067791146670913351979) (f:=77371252455336267181195008) (n:=71560374718350951559725115325935411453992209970705257542095645564920089486763) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z84
  have z86 : 88449690536898941471954471251602666879919784147194743910886533122988669085875*2^154742504910672534362390271 ≤ 10^46582135582293341826703958 :=
    lowerRow (k:=23291067791146670913351979) (e:=77371252455336267181195008) (m:=71560374718350951559725115325935411453992209970705257542095645564920089486763) (j:=46582135582293341826703958) (f:=154742504910672534362390271) (n:=88449690536898941471954471251602666879919784147194743910886533122988669085875) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z85
  have z87 : 67563749886567968263146809441502941255278076372659849856274608762258389258727*2^309485009821345068724780798 ≤ 10^93164271164586683653407916 :=
    lowerRow (k:=46582135582293341826703958) (e:=154742504910672534362390271) (m:=88449690536898941471954471251602666879919784147194743910886533122988669085875) (j:=93164271164586683653407916) (f:=309485009821345068724780798) (n:=67563749886567968263146809441502941255278076372659849856274608762258389258727) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z86
  have z88 : 98557257425829406162485476833299966434923758465396604106895390598178032506394*2^618970019642690137449561854 ≤ 10^186328542329173367306815833 :=
    lowerRow (k:=93164271164586683653407916) (e:=309485009821345068724780798) (m:=67563749886567968263146809441502941255278076372659849856274608762258389258727) (j:=186328542329173367306815833) (f:=618970019642690137449561854) (n:=98557257425829406162485476833299966434923758465396604106895390598178032506394) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z87
  have z89 : 104859635222934939409691629763607479203986661623932279419486376089543715530241*2^1237940039285380274899123967 ≤ 10^372657084658346734613631667 :=
    lowerRow (k:=186328542329173367306815833) (e:=618970019642690137449561854) (m:=98557257425829406162485476833299966434923758465396604106895390598178032506394) (j:=372657084658346734613631667) (f:=1237940039285380274899123967) (n:=104859635222934939409691629763607479203986661623932279419486376089543715530241) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z88
  have z90 : 94959363558520676836937700594463877969685369973085863612705916524323721098095*2^2475880078570760549798248190 ≤ 10^745314169316693469227263334 :=
    lowerRow (k:=372657084658346734613631667) (e:=1237940039285380274899123967) (m:=104859635222934939409691629763607479203986661623932279419486376089543715530241) (j:=745314169316693469227263334) (f:=2475880078570760549798248190) (n:=94959363558520676836937700594463877969685369973085863612705916524323721098095) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z89
  have z91 : 97343445338463103292802848719087758338467173761888782117864731191230166721725*2^4951760157141521099596496639 ≤ 10^1490628338633386938454526669 :=
    lowerRow (k:=745314169316693469227263334) (e:=2475880078570760549798248190) (m:=94959363558520676836937700594463877969685369973085863612705916524323721098095) (j:=1490628338633386938454526669) (f:=4951760157141521099596496639) (n:=97343445338463103292802848719087758338467173761888782117864731191230166721725) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z90
  have z92 : 81834142667050308427268453585757767603489420000275719076338214916093259435636*2^9903520314283042199192993534 ≤ 10^2981256677266773876909053338 :=
    lowerRow (k:=1490628338633386938454526669) (e:=4951760157141521099596496639) (m:=97343445338463103292802848719087758338467173761888782117864731191230166721725) (j:=2981256677266773876909053338) (f:=9903520314283042199192993534) (n:=81834142667050308427268453585757767603489420000275719076338214916093259435636) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z91
  have z93 : 72293657431186632912574614467862241868424820067417984312181791395766191835902*2^19807040628566084398385987327 ≤ 10^5962513354533547753818106677 :=
    lowerRow (k:=2981256677266773876909053338) (e:=9903520314283042199192993534) (m:=81834142667050308427268453585757767603489420000275719076338214916093259435636) (j:=5962513354533547753818106677) (f:=19807040628566084398385987327) (n:=72293657431186632912574614467862241868424820067417984312181791395766191835902) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z92
  have z94 : 112839593343598392919502522457676291916951330702505733237110615833983358124527*2^39614081257132168796771974912 ≤ 10^11925026709067095507636213355 :=
    lowerRow (k:=5962513354533547753818106677) (e:=19807040628566084398385987327) (m:=72293657431186632912574614467862241868424820067417984312181791395766191835902) (j:=11925026709067095507636213355) (f:=39614081257132168796771974912) (n:=112839593343598392919502522457676291916951330702505733237110615833983358124527) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z93
  have z95 : 68726488084242098244078853160307123544239197626547694911793416806171917611165*2^79228162514264337593543950084 ≤ 10^23850053418134191015272426711 :=
    lowerRow (k:=11925026709067095507636213355) (e:=39614081257132168796771974912) (m:=112839593343598392919502522457676291916951330702505733237110615833983358124527) (j:=23850053418134191015272426711) (f:=79228162514264337593543950084) (n:=68726488084242098244078853160307123544239197626547694911793416806171917611165) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z94
  exact lowerClose (k:=23850053418134191015272426711) (m:=68726488084242098244078853160307123544239197626547694911793416806171917611165) (e:=79228162514264337593543950084) (s:=252) (target:=79228162514264337593543950336) (by decide) (by decide) z95

-- 95 fixed mantissa interval steps for k=23850053418134191015272426710.
theorem rationalLowerPower : 10^(Q-1) ≤ 2^S := by
  have z0 : 10^0 ≤ 1*2^0 := by decide
  have z1 : 10^1 ≤ 10*2^0 :=
    upperRow (k:=0) (e:=0) (m:=1) (j:=1) (f:=0) (n:=10) (s:=0) (bit:=1)
      (by decide) (by decide) (by decide) z0
  have z2 : 10^2 ≤ 100*2^0 :=
    upperRow (k:=1) (e:=0) (m:=10) (j:=2) (f:=0) (n:=100) (s:=0) (bit:=0)
      (by decide) (by decide) (by decide) z1
  have z3 : 10^4 ≤ 10000*2^0 :=
    upperRow (k:=2) (e:=0) (m:=100) (j:=4) (f:=0) (n:=10000) (s:=0) (bit:=0)
      (by decide) (by decide) (by decide) z2
  have z4 : 10^9 ≤ 1000000000*2^0 :=
    upperRow (k:=4) (e:=0) (m:=10000) (j:=9) (f:=0) (n:=1000000000) (s:=0) (bit:=1)
      (by decide) (by decide) (by decide) z3
  have z5 : 10^19 ≤ 10000000000000000000*2^0 :=
    upperRow (k:=9) (e:=0) (m:=1000000000) (j:=19) (f:=0) (n:=10000000000000000000) (s:=0) (bit:=1)
      (by decide) (by decide) (by decide) z4
  have z6 : 10^38 ≤ 100000000000000000000000000000000000000*2^0 :=
    upperRow (k:=19) (e:=0) (m:=10000000000000000000) (j:=38) (f:=0) (n:=100000000000000000000000000000000000000) (s:=0) (bit:=0)
      (by decide) (by decide) (by decide) z5
  have z7 : 10^77 ≤ 100000000000000000000000000000000000000000000000000000000000000000000000000000*2^0 :=
    upperRow (k:=38) (e:=0) (m:=100000000000000000000000000000000000000) (j:=77) (f:=0) (n:=100000000000000000000000000000000000000000000000000000000000000000000000000000) (s:=0) (bit:=1)
      (by decide) (by decide) (by decide) z6
  have z8 : 10^154 ≤ 86361685550944446253863518628003995711160003644362813850237034701685918031625*2^256 :=
    upperRow (k:=77) (e:=0) (m:=100000000000000000000000000000000000000000000000000000000000000000000000000000) (j:=154) (f:=256) (n:=86361685550944446253863518628003995711160003644362813850237034701685918031625) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z7
  have z9 : 10^308 ≤ 64411487695971333082270365033688525052048133144396563358430757099322932362695*2^768 :=
    upperRow (k:=154) (e:=256) (m:=86361685550944446253863518628003995711160003644362813850237034701685918031625) (j:=308) (f:=768) (n:=64411487695971333082270365033688525052048133144396563358430757099322932362695) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z8
  have z10 : 10^616 ≤ 71660158729932030402533259877244505981782093226427349553549670059257483782453*2^1791 :=
    upperRow (k:=308) (e:=768) (m:=64411487695971333082270365033688525052048133144396563358430757099322932362695) (j:=616) (f:=1791) (n:=71660158729932030402533259877244505981782093226427349553549670059257483782453) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z9
  have z11 : 10^1233 ≤ 110870664460386669401148107528716844199483478539697735775314489588277341473555*2^3840 :=
    upperRow (k:=616) (e:=1791) (m:=71660158729932030402533259877244505981782093226427349553549670059257483782453) (j:=1233) (f:=3840) (n:=110870664460386669401148107528716844199483478539697735775314489588277341473555) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z10
  have z12 : 10^2466 ≤ 106158411328899484572547001726767795690825610431525011336601296406822710993894*2^7936 :=
    upperRow (k:=1233) (e:=3840) (m:=110870664460386669401148107528716844199483478539697735775314489588277341473555) (j:=2466) (f:=7936) (n:=106158411328899484572547001726767795690825610431525011336601296406822710993894) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z11
  have z13 : 10^4932 ≤ 97326236793074198699620469155227135818513805313336109172385403494419397476782*2^16128 :=
    upperRow (k:=2466) (e:=7936) (m:=106158411328899484572547001726767795690825610431525011336601296406822710993894) (j:=4932) (f:=16128) (n:=97326236793074198699620469155227135818513805313336109172385403494419397476782) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z12
  have z14 : 10^9864 ≤ 81805211657316660803421954788312397173494131206886491501229925677157756193274*2^32512 :=
    upperRow (k:=4932) (e:=16128) (m:=97326236793074198699620469155227135818513805313336109172385403494419397476782) (j:=9864) (f:=32512) (n:=81805211657316660803421954788312397173494131206886491501229925677157756193274) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z13
  have z15 : 10^19728 ≤ 115588080297660334420021218198705283223484801630471920081689650301144407337266*2^65279 :=
    upperRow (k:=9864) (e:=32512) (m:=81805211657316660803421954788312397173494131206886491501229925677157756193274) (j:=19728) (f:=65279) (n:=115588080297660334420021218198705283223484801630471920081689650301144407337266) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z14
  have z16 : 10^39456 ≤ 115384430792295137342208177212548468357107466270996927019389459801420900619967*2^130814 :=
    upperRow (k:=19728) (e:=65279) (m:=115588080297660334420021218198705283223484801630471920081689650301144407337266) (j:=39456) (f:=130814) (n:=115384430792295137342208177212548468357107466270996927019389459801420900619967) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z15
  have z17 : 10^78913 ≤ 71861379720292006967133898687740226597473511857886573584466737617379825782779*2^261888 :=
    upperRow (k:=39456) (e:=130814) (m:=115384430792295137342208177212548468357107466270996927019389459801420900619967) (j:=78913) (f:=261888) (n:=71861379720292006967133898687740226597473511857886573584466737617379825782779) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z16
  have z18 : 10^157826 ≤ 89195348824223128218557580141572827536515707308215788989600241230879290278114*2^524031 :=
    upperRow (k:=78913) (e:=261888) (m:=71861379720292006967133898687740226597473511857886573584466737617379825782779) (j:=157826) (f:=524031) (n:=89195348824223128218557580141572827536515707308215788989600241230879290278114) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z17
  have z19 : 10^315652 ≤ 68707718327539525362768540491761432737459274923792345281985341911195074343396*2^1048318 :=
    upperRow (k:=157826) (e:=524031) (m:=89195348824223128218557580141572827536515707308215788989600241230879290278114) (j:=315652) (f:=1048318) (n:=68707718327539525362768540491761432737459274923792345281985341911195074343396) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z18
  have z20 : 10^631305 ≤ 101922993808785156848832917295430458937502457576363135163699612306688864357646*2^2096894 :=
    upperRow (k:=315652) (e:=1048318) (m:=68707718327539525362768540491761432737459274923792345281985341911195074343396) (j:=631305) (f:=2096894) (n:=101922993808785156848832917295430458937502457576363135163699612306688864357646) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z19
  have z21 : 10^1262611 ≤ 112143851270085641551229055213857268340473390998425753760254396119622973074032*2^4194047 :=
    upperRow (k:=631305) (e:=2096894) (m:=101922993808785156848832917295430458937502457576363135163699612306688864357646) (j:=1262611) (f:=4194047) (n:=112143851270085641551229055213857268340473390998425753760254396119622973074032) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z20
  have z22 : 10^2525222 ≤ 108610557599595984897538210090684292596266396189464857937204593026313269867572*2^8388350 :=
    upperRow (k:=1262611) (e:=4194047) (m:=112143851270085641551229055213857268340473390998425753760254396119622973074032) (j:=2525222) (f:=8388350) (n:=108610557599595984897538210090684292596266396189464857937204593026313269867572) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z21
  have z23 : 10^5050445 ≤ 63671519465368575064696294798897951506094895996034008546077392138380318383737*2^16776960 :=
    upperRow (k:=2525222) (e:=8388350) (m:=108610557599595984897538210090684292596266396189464857937204593026313269867572) (j:=5050445) (f:=16776960) (n:=63671519465368575064696294798897951506094895996034008546077392138380318383737) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z22
  have z24 : 10^10100890 ≤ 70023132283588003709754590115084633968137277715965245585019359370546157253036*2^33554175 :=
    upperRow (k:=5050445) (e:=16776960) (m:=63671519465368575064696294798897951506094895996034008546077392138380318383737) (j:=10100890) (f:=33554175) (n:=70023132283588003709754590115084633968137277715965245585019359370546157253036) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z23
  have z25 : 10^20201781 ≤ 105862997358041942907105733003420191144853878888491907984940163755969694706658*2^67108608 :=
    upperRow (k:=10100890) (e:=33554175) (m:=70023132283588003709754590115084633968137277715965245585019359370546157253036) (j:=20201781) (f:=67108608) (n:=105862997358041942907105733003420191144853878888491907984940163755969694706658) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z24
  have z26 : 10^40403562 ≤ 96785318266950619397842248297654983777083257837120530073304887126468927618996*2^134217472 :=
    upperRow (k:=20201781) (e:=67108608) (m:=105862997358041942907105733003420191144853878888491907984940163755969694706658) (j:=40403562) (f:=134217472) (n:=96785318266950619397842248297654983777083257837120530073304887126468927618996) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z25
  have z27 : 10^80807124 ≤ 80898426600079893473663135758045395039216988473836583233232763668694222108795*2^268435200 :=
    upperRow (k:=40403562) (e:=134217472) (m:=96785318266950619397842248297654983777083257837120530073304887126468927618996) (j:=80807124) (f:=268435200) (n:=80898426600079893473663135758045395039216988473836583233232763668694222108795) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z26
  have z28 : 10^161614248 ≤ 113039767560552954323370163432486333936591770242521384907035991915922178823210*2^536870655 :=
    upperRow (k:=80807124) (e:=268435200) (m:=80898426600079893473663135758045395039216988473836583233232763668694222108795) (j:=161614248) (f:=536870655) (n:=113039767560552954323370163432486333936591770242521384907035991915922178823210) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z27
  have z29 : 10^323228496 ≤ 110352867232193361710089224503139400965123667064250576575375064465433815288750*2^1073741566 :=
    upperRow (k:=161614248) (e:=536870655) (m:=113039767560552954323370163432486333936591770242521384907035991915922178823210) (j:=323228496) (f:=1073741566) (n:=110352867232193361710089224503139400965123667064250576575375064465433815288750) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z28
  have z30 : 10^646456993 ≤ 65730717155295867360885899976716416402175189007803071375168548355836140291658*2^2147483392 :=
    upperRow (k:=323228496) (e:=1073741566) (m:=110352867232193361710089224503139400965123667064250576575375064465433815288750) (j:=646456993) (f:=2147483392) (n:=65730717155295867360885899976716416402175189007803071375168548355836140291658) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z29
  have z31 : 10^1292913986 ≤ 74625601907822467537889537883832469673583573231406151792944053160219432507063*2^4294967039 :=
    upperRow (k:=646456993) (e:=2147483392) (m:=65730717155295867360885899976716416402175189007803071375168548355836140291658) (j:=1292913986) (f:=4294967039) (n:=74625601907822467537889537883832469673583573231406151792944053160219432507063) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z30
  have z32 : 10^2585827972 ≤ 96189307866984868285223166959100481715691674735232391523454933349797164965347*2^8589934333 :=
    upperRow (k:=1292913986) (e:=4294967039) (m:=74625601907822467537889537883832469673583573231406151792944053160219432507063) (j:=2585827972) (f:=8589934333) (n:=96189307866984868285223166959100481715691674735232391523454933349797164965347) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z31
  have z33 : 10^5171655945 ≤ 99881423343252033028539324010872971421975667203586362612433834319597507182894*2^17179868925 :=
    upperRow (k:=2585827972) (e:=8589934333) (m:=96189307866984868285223166959100481715691674735232391523454933349797164965347) (j:=5171655945) (f:=17179868925) (n:=99881423343252033028539324010872971421975667203586362612433834319597507182894) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z32
  have z34 : 10^10343311891 ≤ 107696246725321205918996520636666708445888740707202524075188265184848204997722*2^34359738109 :=
    upperRow (k:=5171655945) (e:=17179868925) (m:=99881423343252033028539324010872971421975667203586362612433834319597507182894) (j:=10343311891) (f:=34359738109) (n:=107696246725321205918996520636666708445888740707202524075188265184848204997722) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z33
  have z35 : 10^20686623783 ≤ 62604026077669583445742524302317139308263148420928978546139725192309673485176*2^68719476478 :=
    upperRow (k:=10343311891) (e:=34359738109) (m:=107696246725321205918996520636666708445888740707202524075188265184848204997722) (j:=20686623783) (f:=68719476478) (n:=62604026077669583445742524302317139308263148420928978546139725192309673485176) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z34
  have z36 : 10^41373247567 ≤ 84618563041491355070874140433802169658388732039480750086198506748252300662173*2^137438953214 :=
    upperRow (k:=20686623783) (e:=68719476478) (m:=62604026077669583445742524302317139308263148420928978546139725192309673485176) (j:=41373247567) (f:=137438953214) (n:=84618563041491355070874140433802169658388732039480750086198506748252300662173) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z35
  have z37 : 10^82746495135 ≤ 77296960206536543663875273308358373203918293509599026718458823627716414849127*2^274877906687 :=
    upperRow (k:=41373247567) (e:=137438953214) (m:=84618563041491355070874140433802169658388732039480750086198506748252300662173) (j:=82746495135) (f:=274877906687) (n:=77296960206536543663875273308358373203918293509599026718458823627716414849127) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z36
  have z38 : 10^165492990270 ≤ 103199106200173732484225964033972228431097898940223979008057900748884745402574*2^549755813629 :=
    upperRow (k:=82746495135) (e:=274877906687) (m:=77296960206536543663875273308358373203918293509599026718458823627716414849127) (j:=165492990270) (f:=549755813629) (n:=103199106200173732484225964033972228431097898940223979008057900748884745402574) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z37
  have z39 : 10^330985980541 ≤ 114969593245349206752313980593787183988190765023668282325305494821793022804764*2^1099511627517 :=
    upperRow (k:=165492990270) (e:=549755813629) (m:=103199106200173732484225964033972228431097898940223979008057900748884745402574) (j:=330985980541) (f:=1099511627517) (n:=114969593245349206752313980593787183988190765023668282325305494821793022804764) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z38
  have z40 : 10^661971961083 ≤ 71345587261528638518986097839942984246575929858602207775634453266190999565654*2^2199023255294 :=
    upperRow (k:=330985980541) (e:=1099511627517) (m:=114969593245349206752313980593787183988190765023668282325305494821793022804764) (j:=661971961083) (f:=2199023255294) (n:=71345587261528638518986097839942984246575929858602207775634453266190999565654) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z39
  have z41 : 10^1323943922167 ≤ 109899407965168367034433509593940110917106254793680162977129707111456839119602*2^4398046510846 :=
    upperRow (k:=661971961083) (e:=2199023255294) (m:=71345587261528638518986097839942984246575929858602207775634453266190999565654) (j:=1323943922167) (f:=4398046510846) (n:=109899407965168367034433509593940110917106254793680162977129707111456839119602) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z40
  have z42 : 10^2647887844335 ≤ 65191628971846607210431216197423474659063098642187796910711408310394296733074*2^8796093021952 :=
    upperRow (k:=1323943922167) (e:=4398046510846) (m:=109899407965168367034433509593940110917106254793680162977129707111456839119602) (j:=2647887844335) (f:=8796093021952) (n:=65191628971846607210431216197423474659063098642187796910711408310394296733074) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z41
  have z43 : 10^5295775688670 ≤ 73406542985723820473616777415294014378694255797026399932484464387751990764252*2^17592186044159 :=
    upperRow (k:=2647887844335) (e:=8796093021952) (m:=65191628971846607210431216197423474659063098642187796910711408310394296733074) (j:=5295775688670) (f:=17592186044159) (n:=73406542985723820473616777415294014378694255797026399932484464387751990764252) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z42
  have z44 : 10^10591551377340 ≤ 93072343518582375625897159108480362859152072654875016803369440598155813915267*2^35184372088573 :=
    upperRow (k:=5295775688670) (e:=17592186044159) (m:=73406542985723820473616777415294014378694255797026399932484464387751990764252) (j:=10591551377340) (f:=35184372088573) (n:=93072343518582375625897159108480362859152072654875016803369440598155813915267) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z43
  have z45 : 10^21183102754681 ≤ 93513093004644574440898548142864711163553549882542517739333853565598227613840*2^70368744177405 :=
    upperRow (k:=10591551377340) (e:=35184372088573) (m:=93072343518582375625897159108480362859152072654875016803369440598155813915267) (j:=21183102754681) (f:=70368744177405) (n:=93513093004644574440898548142864711163553549882542517739333853565598227613840) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z44
  have z46 : 10^42366205509363 ≤ 94400863445138111262675750675163816325424940247933722935428267385894003708146*2^140737488355069 :=
    upperRow (k:=21183102754681) (e:=70368744177405) (m:=93513093004644574440898548142864711163553549882542517739333853565598227613840) (j:=42366205509363) (f:=140737488355069) (n:=94400863445138111262675750675163816325424940247933722935428267385894003708146) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z45
  have z47 : 10^84732411018727 ≤ 96201768595385462171563367174431735494589779038313224192666489341107765713091*2^281474976710397 :=
    upperRow (k:=42366205509363) (e:=140737488355069) (m:=94400863445138111262675750675163816325424940247933722935428267385894003708146) (j:=84732411018727) (f:=281474976710397) (n:=96201768595385462171563367174431735494589779038313224192666489341107765713091) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z46
  have z48 : 10^169464822037455 ≤ 99907303057555984178329418443772618909593952725364494396418936016750105156620*2^562949953421053 :=
    upperRow (k:=84732411018727) (e:=281474976710397) (m:=96201768595385462171563367174431735494589779038313224192666489341107765713091) (j:=169464822037455) (f:=562949953421053) (n:=99907303057555984178329418443772618909593952725364494396418936016750105156620) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z47
  have z49 : 10^338929644074911 ≤ 107752063094065169413565478211386008826319351706370140973086061137219837660435*2^1125899906842365 :=
    upperRow (k:=169464822037455) (e:=562949953421053) (m:=99907303057555984178329418443772618909593952725364494396418936016750105156620) (j:=338929644074911) (f:=1125899906842365) (n:=107752063094065169413565478211386008826319351706370140973086061137219837660435) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z48
  have z50 : 10^677859288149823 ≤ 62668935209120999893183704750813646407623584105258382090212181179336899205012*2^2251799813684990 :=
    upperRow (k:=338929644074911) (e:=1125899906842365) (m:=107752063094065169413565478211386008826319351706370140973086061137219837660435) (j:=677859288149823) (f:=2251799813684990) (n:=62668935209120999893183704750813646407623584105258382090212181179336899205012) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z49
  have z51 : 10^1355718576299647 ≤ 84794122511163053703127104364137777746441268792049473592251907556623480475752*2^4503599627370238 :=
    upperRow (k:=677859288149823) (e:=2251799813684990) (m:=62668935209120999893183704750813646407623584105258382090212181179336899205012) (j:=1355718576299647) (f:=4503599627370238) (n:=84794122511163053703127104364137777746441268792049473592251907556623480475752) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z50
  have z52 : 10^2711437152599295 ≤ 77618031376285518677454074437311073173902321211234287718019367228897732791586*2^9007199254740735 :=
    upperRow (k:=1355718576299647) (e:=4503599627370238) (m:=84794122511163053703127104364137777746441268792049473592251907556623480475752) (j:=2711437152599295) (f:=9007199254740735) (n:=77618031376285518677454074437311073173902321211234287718019367228897732791586) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z51
  have z53 : 10^5422874305198590 ≤ 104058210442730572833505895944589454934910885504876915001476656959505558839739*2^18014398509481725 :=
    upperRow (k:=2711437152599295) (e:=9007199254740735) (m:=77618031376285518677454074437311073173902321211234287718019367228897732791586) (j:=5422874305198590) (f:=18014398509481725) (n:=104058210442730572833505895944589454934910885504876915001476656959505558839739) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z52
  have z54 : 10^10845748610397181 ≤ 58445870697346168459365779331495959958188002244288777347723301512769450836645*2^36028797018963710 :=
    upperRow (k:=5422874305198590) (e:=18014398509481725) (m:=104058210442730572833505895944589454934910885504876915001476656959505558839739) (j:=10845748610397181) (f:=36028797018963710) (n:=58445870697346168459365779331495959958188002244288777347723301512769450836645) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z53
  have z55 : 10^21691497220794363 ≤ 73751147942627815547354032987881038623746120349768881726573592667611377654067*2^72057594037927678 :=
    upperRow (k:=10845748610397181) (e:=36028797018963710) (m:=58445870697346168459365779331495959958188002244288777347723301512769450836645) (j:=21691497220794363) (f:=72057594037927678) (n:=73751147942627815547354032987881038623746120349768881726573592667611377654067) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z54
  have z56 : 10^43382994441588727 ≤ 58717653540515783380105542249391095396181604912563489330012795307800888684701*2^144115188075855615 :=
    upperRow (k:=21691497220794363) (e:=72057594037927678) (m:=73751147942627815547354032987881038623746120349768881726573592667611377654067) (j:=43382994441588727) (f:=144115188075855615) (n:=58717653540515783380105542249391095396181604912563489330012795307800888684701) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z55
  have z57 : 10^86765988883177455 ≤ 74438652502371008037987227299851311238584357253890089451457487025157306599129*2^288230376151711488 :=
    upperRow (k:=43382994441588727) (e:=144115188075855615) (m:=58717653540515783380105542249391095396181604912563489330012795307800888684701) (j:=86765988883177455) (f:=288230376151711488) (n:=74438652502371008037987227299851311238584357253890089451457487025157306599129) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z56
  have z58 : 10^173531977766354910 ≤ 95707971466206464360455457836416736879613287291392896612715616610063747669637*2^576460752303423231 :=
    upperRow (k:=86765988883177455) (e:=288230376151711488) (m:=74438652502371008037987227299851311238584357253890089451457487025157306599129) (j:=173531977766354910) (f:=576460752303423231) (n:=95707971466206464360455457836416736879613287291392896612715616610063747669637) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z57
  have z59 : 10^347063955532709820 ≤ 79107440434922233466933741807396925668209769701761447551000298215436949614270*2^1152921504606846718 :=
    upperRow (k:=173531977766354910) (e:=576460752303423231) (m:=95707971466206464360455457836416736879613287291392896612715616610063747669637) (j:=347063955532709820) (f:=1152921504606846718) (n:=79107440434922233466933741807396925668209769701761447551000298215436949614270) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z58
  have z60 : 10^694127911065419641 ≤ 67556289611233802255734409662192783685122345196861816847155928642967313207056*2^2305843009213693695 :=
    upperRow (k:=347063955532709820) (e:=1152921504606846718) (m:=79107440434922233466933741807396925668209769701761447551000298215436949614270) (j:=694127911065419641) (f:=2305843009213693695) (n:=67556289611233802255734409662192783685122345196861816847155928642967313207056) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z59
  have z61 : 10^1388255822130839283 ≤ 98535493575110920948788517387261022127710047811215595743669529888811973087513*2^4611686018427387648 :=
    upperRow (k:=694127911065419641) (e:=2305843009213693695) (m:=67556289611233802255734409662192783685122345196861816847155928642967313207056) (j:=1388255822130839283) (f:=4611686018427387648) (n:=98535493575110920948788517387261022127710047811215595743669529888811973087513) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z60
  have z62 : 10^2776511644261678566 ≤ 83850663357421638448654671929391840442318131583002889628935646486706614333816*2^9223372036854775552 :=
    upperRow (k:=1388255822130839283) (e:=4611686018427387648) (m:=98535493575110920948788517387261022127710047811215595743669529888811973087513) (j:=2776511644261678566) (f:=9223372036854775552) (n:=83850663357421638448654671929391840442318131583002889628935646486706614333816) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z61
  have z63 : 10^5553023288523357132 ≤ 60720328925663776488010888303558219358288203701035477337897034953862629693718*2^18446744073709551360 :=
    upperRow (k:=2776511644261678566) (e:=9223372036854775552) (m:=83850663357421638448654671929391840442318131583002889628935646486706614333816) (j:=5553023288523357132) (f:=18446744073709551360) (n:=60720328925663776488010888303558219358288203701035477337897034953862629693718) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z62
  have z64 : 10^11106046577046714264 ≤ 63682387443314372836407971689057003344198937983373776692211667829628978859182*2^36893488147419102975 :=
    upperRow (k:=5553023288523357132) (e:=18446744073709551360) (m:=60720328925663776488010888303558219358288203701035477337897034953862629693718) (j:=11106046577046714264) (f:=36893488147419102975) (n:=63682387443314372836407971689057003344198937983373776692211667829628978859182) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z63
  have z65 : 10^22212093154093428529 ≤ 87558798213079041968774738520491083088781620152169651754579106728447425216969*2^73786976294838206208 :=
    upperRow (k:=11106046577046714264) (e:=36893488147419102975) (m:=63682387443314372836407971689057003344198937983373776692211667829628978859182) (j:=22212093154093428529) (f:=73786976294838206208) (n:=87558798213079041968774738520491083088781620152169651754579106728447425216969) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z64
  have z66 : 10^44424186308186857058 ≤ 66209558830967226357919659101920174143989032302367345454466054904399517205298*2^147573952589676412672 :=
    upperRow (k:=22212093154093428529) (e:=73786976294838206208) (m:=87558798213079041968774738520491083088781620152169651754579106728447425216969) (j:=44424186308186857058) (f:=147573952589676412672) (n:=66209558830967226357919659101920174143989032302367345454466054904399517205298) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z65
  have z67 : 10^88848372616373714116 ≤ 75716842307023129307211099496009779729347003316956452408133914144657334444007*2^295147905179352825599 :=
    upperRow (k:=44424186308186857058) (e:=147573952589676412672) (m:=66209558830967226357919659101920174143989032302367345454466054904399517205298) (j:=88848372616373714116) (f:=295147905179352825599) (n:=75716842307023129307211099496009779729347003316956452408133914144657334444007) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z66
  have z68 : 10^177696745232747428232 ≤ 99023003155193554792143814653591854783132105504995620785599211065597971327538*2^590295810358705651453 :=
    upperRow (k:=88848372616373714116) (e:=295147905179352825599) (m:=75716842307023129307211099496009779729347003316956452408133914144657334444007) (j:=177696745232747428232) (f:=590295810358705651453) (n:=99023003155193554792143814653591854783132105504995620785599211065597971327538) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z67
  have z69 : 10^355393490465494856465 ≤ 105853033856407941786670069655208582041423477121353927661644957827662510756334*2^1180591620717411303165 :=
    upperRow (k:=177696745232747428232) (e:=590295810358705651453) (m:=99023003155193554792143814653591854783132105504995620785599211065597971327538) (j:=355393490465494856465) (f:=1180591620717411303165) (n:=105853033856407941786670069655208582041423477121353927661644957827662510756334) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z68
  have z70 : 10^710786980930989712931 ≤ 60479438029880466212573644307637055994743364237739488559667818088988469871567*2^2361183241434822606590 :=
    upperRow (k:=355393490465494856465) (e:=1180591620717411303165) (m:=105853033856407941786670069655208582041423477121353927661644957827662510756334) (j:=710786980930989712931) (f:=2361183241434822606590) (n:=60479438029880466212573644307637055994743364237739488559667818088988469871567) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z69
  have z71 : 10^1421573961861979425863 ≤ 78972632079242429361241172376563418138958642650761152023174000625358058787631*2^4722366482869645213438 :=
    upperRow (k:=710786980930989712931) (e:=2361183241434822606590) (m:=60479438029880466212573644307637055994743364237739488559667818088988469871567) (j:=1421573961861979425863) (f:=4722366482869645213438) (n:=78972632079242429361241172376563418138958642650761152023174000625358058787631) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z70
  have z72 : 10^2843147923723958851727 ≤ 67326238115685358762994409166953853016329946179198946353204468171772223010449*2^9444732965739290427135 :=
    upperRow (k:=1421573961861979425863) (e:=4722366482869645213438) (m:=78972632079242429361241172376563418138958642650761152023174000625358058787631) (j:=2843147923723958851727) (f:=9444732965739290427135) (n:=67326238115685358762994409166953853016329946179198946353204468171772223010449) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z71
  have z73 : 10^5686295847447917703455 ≤ 97865544370650669980761810074972655336517827321619242453604448412226097127393*2^18889465931478580854528 :=
    upperRow (k:=2843147923723958851727) (e:=9444732965739290427135) (m:=67326238115685358762994409166953853016329946179198946353204468171772223010449) (j:=5686295847447917703455) (f:=18889465931478580854528) (n:=97865544370650669980761810074972655336517827321619242453604448412226097127393) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z72
  have z74 : 10^11372591694895835406910 ≤ 82714327360778036955233981724693054097022800337098740119535789085659934727800*2^37778931862957161709312 :=
    upperRow (k:=5686295847447917703455) (e:=18889465931478580854528) (m:=97865544370650669980761810074972655336517827321619242453604448412226097127393) (j:=11372591694895835406910) (f:=37778931862957161709312) (n:=82714327360778036955233981724693054097022800337098740119535789085659934727800) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z73
  have z75 : 10^22745183389791670813820 ≤ 59085728531281216263002309670656345550412012256996449249049674416172371634584*2^75557863725914323418880 :=
    upperRow (k:=11372591694895835406910) (e:=37778931862957161709312) (m:=82714327360778036955233981724693054097022800337098740119535789085659934727800) (j:=22745183389791670813820) (f:=75557863725914323418880) (n:=59085728531281216263002309670656345550412012256996449249049674416172371634584) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z74
  have z76 : 10^45490366779583341627640 ≤ 60299858808440576886228929304988727540768667559366180281313671373069558612326*2^151115727451828646838015 :=
    upperRow (k:=22745183389791670813820) (e:=75557863725914323418880) (m:=59085728531281216263002309670656345550412012256996449249049674416172371634584) (j:=45490366779583341627640) (f:=151115727451828646838015) (n:=60299858808440576886228929304988727540768667559366180281313671373069558612326) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z75
  have z77 : 10^90980733559166683255281 ≤ 78504347668900925168868812709859054228673552698741322773057767642846981463137*2^302231454903657293676288 :=
    upperRow (k:=45490366779583341627640) (e:=151115727451828646838015) (m:=60299858808440576886228929304988727540768667559366180281313671373069558612326) (j:=90980733559166683255281) (f:=302231454903657293676288) (n:=78504347668900925168868812709859054228673552698741322773057767642846981463137) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z76
  have z78 : 10^181961467118333366510562 ≤ 106448249505002424346471028417011236258563739582886496400877322954515483901829*2^604462909807314587352831 :=
    upperRow (k:=90980733559166683255281) (e:=302231454903657293676288) (m:=78504347668900925168868812709859054228673552698741322773057767642846981463137) (j:=181961467118333366510562) (f:=604462909807314587352831) (n:=106448249505002424346471028417011236258563739582886496400877322954515483901829) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z77
  have z79 : 10^363922934236666733021124 ≤ 97858410685170928783390185278207324815197896930044944920040099006147228302638*2^1208925819614629174705918 :=
    upperRow (k:=181961467118333366510562) (e:=604462909807314587352831) (m:=106448249505002424346471028417011236258563739582886496400877322954515483901829) (j:=363922934236666733021124) (f:=1208925819614629174705918) (n:=97858410685170928783390185278207324815197896930044944920040099006147228302638) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z78
  have z80 : 10^727845868473333466042249 ≤ 103377836570089299393373942052143796730210817590164592571763868901169137371658*2^2417851639229258349412095 :=
    upperRow (k:=363922934236666733021124) (e:=1208925819614629174705918) (m:=97858410685170928783390185278207324815197896930044944920040099006147228302638) (j:=727845868473333466042249) (f:=2417851639229258349412095) (n:=103377836570089299393373942052143796730210817590164592571763868901169137371658) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z79
  have z81 : 10^1455691736946666932084498 ≤ 92294535527458222913018178743142720538392339168068107791189772830177235768063*2^4835703278458516698824446 :=
    upperRow (k:=727845868473333466042249) (e:=2417851639229258349412095) (m:=103377836570089299393373942052143796730210817590164592571763868901169137371658) (j:=1455691736946666932084498) (f:=4835703278458516698824446) (n:=92294535527458222913018178743142720538392339168068107791189772830177235768063) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z80
  have z82 : 10^2911383473893333864168997 ≤ 91956641256068537550551019739156679272503566014541596217348012223406701295148*2^9671406556917033397649151 :=
    upperRow (k:=1455691736946666932084498) (e:=4835703278458516698824446) (m:=92294535527458222913018178743142720538392339168068107791189772830177235768063) (j:=2911383473893333864168997) (f:=9671406556917033397649151) (n:=91956641256068537550551019739156679272503566014541596217348012223406701295148) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z81
  have z83 : 10^5822766947786667728337994 ≤ 73027647456698382635412121083349945886620084624482628159772132570697024982723*2^19342813113834066795298558 :=
    upperRow (k:=2911383473893333864168997) (e:=9671406556917033397649151) (m:=91956641256068537550551019739156679272503566014541596217348012223406701295148) (j:=5822766947786667728337994) (f:=19342813113834066795298558) (n:=73027647456698382635412121083349945886620084624482628159772132570697024982723) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z82
  have z84 : 10^11645533895573335456675989 ≤ 115142522433673159043275197523106618834312326535188208053889400102572104272691*2^38685626227668133590597374 :=
    upperRow (k:=5822766947786667728337994) (e:=19342813113834066795298558) (m:=73027647456698382635412121083349945886620084624482628159772132570697024982723) (j:=11645533895573335456675989) (f:=38685626227668133590597374) (n:=115142522433673159043275197523106618834312326535188208053889400102572104272691) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z83
  have z85 : 10^23291067791146670913351979 ≤ 71560374718350951559725115325935411453992209970705257874066684082646223702449*2^77371252455336267181195008 :=
    upperRow (k:=11645533895573335456675989) (e:=38685626227668133590597374) (m:=115142522433673159043275197523106618834312326535188208053889400102572104272691) (j:=23291067791146670913351979) (f:=77371252455336267181195008) (n:=71560374718350951559725115325935411453992209970705257874066684082646223702449) (s:=260) (bit:=1)
      (by decide) (by decide) (by decide) z84
  have z86 : 10^46582135582293341826703958 ≤ 88449690536898941471954471251602666879919784147194744731528843610388942913140*2^154742504910672534362390271 :=
    upperRow (k:=23291067791146670913351979) (e:=77371252455336267181195008) (m:=71560374718350951559725115325935411453992209970705257874066684082646223702449) (j:=46582135582293341826703958) (f:=154742504910672534362390271) (n:=88449690536898941471954471251602666879919784147194744731528843610388942913140) (s:=255) (bit:=0)
      (by decide) (by decide) (by decide) z85
  have z87 : 10^93164271164586683653407916 ≤ 67563749886567968263146809441502941255278076372659851109996842849113763255907*2^309485009821345068724780798 :=
    upperRow (k:=46582135582293341826703958) (e:=154742504910672534362390271) (m:=88449690536898941471954471251602666879919784147194744731528843610388942913140) (j:=93164271164586683653407916) (f:=309485009821345068724780798) (n:=67563749886567968263146809441502941255278076372659851109996842849113763255907) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z86
  have z88 : 10^186328542329173367306815833 ≤ 98557257425829406162485476833299966434923758465396607764579434862548383381538*2^618970019642690137449561854 :=
    upperRow (k:=93164271164586683653407916) (e:=309485009821345068724780798) (m:=67563749886567968263146809441502941255278076372659851109996842849113763255907) (j:=186328542329173367306815833) (f:=618970019642690137449561854) (n:=98557257425829406162485476833299966434923758465396607764579434862548383381538) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z87
  have z89 : 10^372657084658346734613631667 ≤ 104859635222934939409691629763607479203986661623932287202645620977259079324618*2^1237940039285380274899123967 :=
    upperRow (k:=186328542329173367306815833) (e:=618970019642690137449561854) (m:=98557257425829406162485476833299966434923758465396607764579434862548383381538) (j:=372657084658346734613631667) (f:=1237940039285380274899123967) (n:=104859635222934939409691629763607479203986661623932287202645620977259079324618) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z88
  have z90 : 10^745314169316693469227263334 ≤ 94959363558520676836937700594463877969685369973085877709337986583272880055766*2^2475880078570760549798248190 :=
    upperRow (k:=372657084658346734613631667) (e:=1237940039285380274899123967) (m:=104859635222934939409691629763607479203986661623932287202645620977259079324618) (j:=745314169316693469227263334) (f:=2475880078570760549798248190) (n:=94959363558520676836937700594463877969685369973085877709337986583272880055766) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z89
  have z91 : 10^1490628338633386938454526669 ≤ 97343445338463103292802848719087758338467173761888811018958461090831219145401*2^4951760157141521099596496639 :=
    upperRow (k:=745314169316693469227263334) (e:=2475880078570760549798248190) (m:=94959363558520676836937700594463877969685369973085877709337986583272880055766) (j:=1490628338633386938454526669) (f:=4951760157141521099596496639) (n:=97343445338463103292802848719087758338467173761888811018958461090831219145401) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z90
  have z92 : 10^2981256677266773876909053338 ≤ 81834142667050308427268453585757767603489420000275767669157573280878187541415*2^9903520314283042199192993534 :=
    upperRow (k:=1490628338633386938454526669) (e:=4951760157141521099596496639) (m:=97343445338463103292802848719087758338467173761888811018958461090831219145401) (j:=2981256677266773876909053338) (f:=9903520314283042199192993534) (n:=81834142667050308427268453585757767603489420000275767669157573280878187541415) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z91
  have z93 : 10^5962513354533547753818106677 ≤ 72293657431186632912574614467862241868424820067418070167608922878697392562714*2^19807040628566084398385987327 :=
    upperRow (k:=2981256677266773876909053338) (e:=9903520314283042199192993534) (m:=81834142667050308427268453585757767603489420000275767669157573280878187541415) (j:=5962513354533547753818106677) (f:=19807040628566084398385987327) (n:=72293657431186632912574614467862241868424820067418070167608922878697392562714) (s:=259) (bit:=1)
      (by decide) (by decide) (by decide) z92
  have z94 : 10^11925026709067095507636213355 ≤ 112839593343598392919502522457676291916951330702506001252088086824014364693676*2^39614081257132168796771974912 :=
    upperRow (k:=5962513354533547753818106677) (e:=19807040628566084398385987327) (m:=72293657431186632912574614467862241868424820067418070167608922878697392562714) (j:=11925026709067095507636213355) (f:=39614081257132168796771974912) (n:=112839593343598392919502522457676291916951330702506001252088086824014364693676) (s:=258) (bit:=1)
      (by decide) (by decide) (by decide) z93
  have z95 : 10^23850053418134191015272426710 ≤ 109962380934787357190526165056491397670782716202476834220997432949862501249377*2^79228162514264337593543950080 :=
    upperRow (k:=11925026709067095507636213355) (e:=39614081257132168796771974912) (m:=112839593343598392919502522457676291916951330702506001252088086824014364693676) (j:=23850053418134191015272426710) (f:=79228162514264337593543950080) (n:=109962380934787357190526165056491397670782716202476834220997432949862501249377) (s:=256) (bit:=0)
      (by decide) (by decide) (by decide) z94
  exact upperClose (k:=23850053418134191015272426710) (m:=109962380934787357190526165056491397670782716202476834220997432949862501249377) (e:=79228162514264337593543950080) (s:=256) (target:=79228162514264337593543950336) (by decide) (by decide) z95

def upperDigits (b : Nat) : Nat := b*Q/S+1

theorem quotientUpperExponent (b : Nat) : b*Q < upperDigits b * S := by
  let d := b*Q/S
  have he : S*d+(b*Q)%S=b*Q := divIdentity (b*Q) S
  have hr : (b*Q)%S < S := Nat.mod_lt _ (by decide)
  change b*Q < (d+1)*S
  rw [Nat.add_mul, Nat.one_mul, Nat.mul_comm d S]
  omega

/-- This is the upper side of the tight decimal-size estimate, using the
    checked lower endpoint 2^S ≤ 10^Q. Raising both sides to S is sound
    because Nat powers with positive exponent reflect order. -/
theorem upperPower (b : Nat) : 2^b ≤ 10^(upperDigits b) := by
  have hm : Q*b ≤ upperDigits b*S := by
    rw [Nat.mul_comm Q b]
    exact Nat.le_of_lt (quotientUpperExponent b)
  apply powReflect (n:=S) (by decide)
  calc
    (2^b)^S = 2^(b*S) := (powPow 2 b S).symm
    _ = (2^S)^b := by rw [Nat.mul_comm b S, powPow]
    _ ≤ (10^Q)^b := powBaseMono rationalUpperPower b
    _ = 10^(Q*b) := (powPow 10 Q b).symm
    _ ≤ 10^(upperDigits b*S) := powExponentMono (by decide) hm
    _ = (10^(upperDigits b))^S := powPow _ _ _

theorem quotientLowerExponent (b : Nat) (hb : 1 ≤ b)
    (hmax : b < 2^64) : (upperDigits b-2)*S ≤ (b-1)*(Q-1) := by
  by_cases hu : upperDigits b ≤ 2
  · have hz : upperDigits b-2=0 := by omega
    simp [hz]
  · let d := b*Q/S
    let k := b-1
    let p := Q-1
    have hd : d+1=upperDigits b := rfl
    have hk : k+1=b := by dsimp [k]; omega
    have hp : p+1=Q := by decide
    have hd0 : 1≤d := by omega
    have hd1 : (d-1)+1=d := by omega
    have hde : upperDigits b-2=d-1 := by omega
    have hprod : b*Q=k*p+k+p+1 := by
      calc
        b*Q = (k+1)*(p+1) := by rw [hk,hp]
        _ = k*p+k+p+1 := by
          simp [Nat.add_mul,Nat.mul_add,Nat.add_assoc,Nat.add_comm,Nat.add_left_comm]
    have hmargin : k+p+1≤S := by
      change b-1+(Q-1)+1≤S
      unfold Q S
      have hb' : b<18446744073709551616 := hmax
      omega
    have hsplit : S*d+(b*Q)%S=b*Q := divIdentity (b*Q) S
    have hle : d*S≤b*Q := by
      rw [Nat.mul_comm d S]
      omega
    have hdist : (d-1)*S + S=d*S := by
      calc
        (d-1)*S+S=((d-1)+1)*S := by rw [Nat.add_mul,Nat.one_mul]
        _=d*S := by rw [hd1]
    change (upperDigits b-2)*S ≤ k*p
    rw [hde]
    omega

/-- One extra allocated digit is enough: the lower endpoint 10^(Q−1)
    ≤ 2^S, together with b+Q<S, proves 10^(U−2) ≤ 2^(b−1).
    Truncated subtraction handles U=1 without negative exponents. -/
theorem lowerPower (b : Nat) (hb : 1≤b) (hmax : b<2^64) :
    10^(upperDigits b-2) ≤ 2^(b-1) := by
  have hm := quotientLowerExponent b hb hmax
  apply powReflect (n:=S) (by decide)
  calc
    (10^(upperDigits b-2))^S = 10^((upperDigits b-2)*S) :=
      (powPow 10 (upperDigits b-2) S).symm
    _ ≤ 10^((b-1)*(Q-1)) := powExponentMono (by decide) hm
    _ = (10^(Q-1))^(b-1) := by rw [Nat.mul_comm (b-1) (Q-1), powPow]
    _ ≤ (2^S)^(b-1) := powBaseMono rationalLowerPower (b-1)
    _ = 2^(S*(b-1)) := (powPow 2 S (b-1)).symm
    _ = (2^(b-1))^S := by rw [Nat.mul_comm S (b-1), powPow]

/-- For every positive input with exact bit width b in the C range, digit
    count d satisfies d ≤ U ≤ d+1. No real logarithm is imported or assumed. -/
theorem tightLengthPositive (xs : List Nat) (h : WordsOK xs)
    (b : Nat) (hb : 1≤b) (hmax : b<2^64) (hx : 0<value xs)
    (hl : 2^(b-1)≤value xs) (hu : value xs<2^b) :
    (decimal xs).length ≤ upperDigits b ∧
      upperDigits b ≤ (decimal xs).length+1 := by
  have hr := decimalReads xs h
  have hc := decimalCanonical xs h
  have h1 : 0<readDigits (decimal xs) := by rw [hr]; exact hx
  have h2 : readDigits (decimal xs)<10^(upperDigits b) := by
    rw [hr]; exact Nat.lt_of_lt_of_le hu (upperPower b)
  have h3 : 10^(upperDigits b-2)≤readDigits (decimal xs) := by
    rw [hr]; exact Nat.le_trans (lowerPower b hb hmax) hl
  -- Alternative to omega for the final slack: split on U<=2, then subtract 1.
  have hD := canonicalLengthUpper _ hc h1 _ h2
  have hL := digitsLengthLower _ hc.1 _ h3
  exact ⟨hD,by omega⟩

theorem tightLengthZero (xs : List Nat) (h : WordsOK xs) (hz : value xs=0) :
    upperDigits 1=(decimal xs).length := by
  rw [decimalZero xs h hz]
  decide

/-- This explicitly includes the zero convention rather than letting
    zero masquerade as a positive value of width 0. -/
theorem tightLength (xs : List Nat) (h : WordsOK xs)
    (b : Nat) (hb : 1≤b) (hmax : b<2^64)
    (hw : (value xs=0 ∧ b=1) ∨
      (0<value xs ∧ 2^(b-1)≤value xs ∧ value xs<2^b)) :
    (decimal xs).length≤upperDigits b ∧
      upperDigits b≤(decimal xs).length+1 := by
  cases hw with
  | inl hz =>
    rw [hz.2]
    have h0 := tightLengthZero xs h hz.1
    omega
  | inr hp => exact tightLengthPositive xs h b hb hmax hp.1 hp.2.1 hp.2.2

-- C-candidate arithmetic obligations. These are mathematical statements
-- about ordinary Nat values, not propositions about pointer liveness or ABI.
theorem divisionFits64 (r x : Nat) (hr : r<R) (hx : x<B) :
    r*B+x<2^62 ∧ (r*B+x)/R<B ∧ (r*B+x)%R<R := by
  have hv := divisionStepBound hr hx
  exact ⟨Nat.lt_trans hv (by decide), quotientBound (by decide) hv,
    Nat.mod_lt _ (by decide)⟩

theorem radixProductFits64 : R*B<2^62 ∧ 2^62<2^64 := by decide

theorem mulAddCarryBound (a q old carry : Nat)
    (ha : a<B) (hq : q<B) (hp : old<B) (hc : carry<B) :
    a*q+old+carry≤M64 := by
  have ha' : a≤B-1 := by omega
  have hq' : q≤B-1 := by omega
  have hprod := mulPair ha' hq'
  have hsum : a*q+old+carry≤(B-1)*(B-1)+(B-1)+(B-1) := by omega
  exact Nat.le_trans hsum (show (B-1)*(B-1)+(B-1)+(B-1)≤M64 by decide)

theorem mulAddSplitFits (a q old carry : Nat)
    (ha : a<B) (hq : q<B) (hp : old<B) (hc : carry<B) :
    (a*q+old+carry)/B<B ∧ (a*q+old+carry)%B<B := by
  have h := mulAddCarryBound a q old carry ha hq hp hc
  have hpB : 0<B*B := by decide
  have hv : a*q+old+carry<B*B := by unfold M64 at h; omega
  exact ⟨quotientBound (by decide) hv, Nat.mod_lt _ (by decide)⟩

theorem assembleTwoWords (lo hi : Nat) (hl : lo<B) (hh : hi<B) :
    lo+B*hi<2^64 := by
  have h1 : hi+1≤B := hh
  calc
    lo+B*hi < B+B*hi := by omega
    _ = B*(hi+1) := by simp [Nat.mul_add,Nat.add_comm]
    _ ≤ B*B := Nat.mul_le_mul_left _ h1
    _ = 2^64 := by decide

theorem fiveWordProductFits (b : Nat) (h : b<2^64) : b*Q<B^5 := by
  have h1 : b≤2^64-1 := by omega
  exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_right Q h1) (by decide)

theorem sizeHelperFits64 (b : Nat) (h : b<2^64) :
    1≤upperDigits b ∧ upperDigits b≤2^63 := by
  have h1 : b≤2^64-1 := by omega
  have h2 : b*Q<S*2^63 := Nat.lt_of_le_of_lt
    (Nat.mul_le_mul_right Q h1) (by decide)
  have hd : b*Q/S<2^63 := quotientBound (by decide) h2
  exact ⟨Nat.succ_le_succ (Nat.zero_le _), hd⟩

-- Constants and local high/low split arithmetic used by the C candidate.
theorem qFits95 : Q<2^95 := by decide

theorem carrySplitIdentity (a q old carry : Nat) :
    B*((a*q+old+carry)/B)+(a*q+old+carry)%B=a*q+old+carry :=
  divIdentity _ B

theorem decimalSplitIdentity (r x : Nat) :
    R*((r*B+x)/R)+(r*B+x)%R=r*B+x :=
  divIdentity _ R

-- For a positive input, the high group is at most 9 digits and nonzero.
-- This uses the canonical parser bound rather than inspecting buffer cells.
theorem highGroupLength (r : Nat) (h : r<R) :
    (naturalDigits r).length≤9 := by
  obtain ⟨hc,hr⟩ := naturalDigitsSpec r h
  by_cases hz : r=0
  · have h0 : naturalDigits r=[0] :=
      canonicalZero hc (hr.trans hz)
    rw [h0]
    decide
  · have hp : 0<readDigits (naturalDigits r) := by omega
    have hu : readDigits (naturalDigits r)<10^9 := by
      rw [hr]; exact h
    exact canonicalLengthUpper _ hc hp 9 hu

theorem qFitsThreeWords : Q<B^3 := by decide
theorem twoToFiveRadices : B^2=2^64 ∧ B^3=S ∧ B^5=2^160 := by decide

/-- The high two words of the five-word product give division by B^3,
    with p0,p1,p2 contributing only the remainder. -/
theorem highTwoWords (p0 p1 p2 p3 p4 : Nat)
    (h0 : p0<B) (h1 : p1<B) (h2 : p2<B) :
    value [p0,p1,p2,p3,p4]/S=p3+B*p4 := by
  let low := value [p0,p1,p2]
  let high := p3+B*p4
  have hW : WordsOK [p0,p1,p2] := by
    intro x hx
    simp at hx
    rcases hx with he | he | he
    · simpa [he] using h0
    · simpa [he] using h1
    · simpa [he] using h2
  have hL : low<S := by
    have hh := wordsMagnitude [p0,p1,p2] hW
    change low<B^3 at hh
    exact hh
  have hX : value [p0,p1,p2,p3,p4]=low+S*high := by
    -- Use B^3=S symbolically; do not expand a high word into bits.
    -- Alternative if AC simplification misses a term: expand value three times,
    -- group the common tail as B*(B*(B*high)), then use mul_assoc.
    have hBS : B^3=S := by decide
    rw [←hBS]
    simp [low,high,value,Nat.pow_succ,Nat.mul_add,Nat.add_mul,
      Nat.mul_assoc,Nat.mul_comm,Nat.mul_left_comm,Nat.add_assoc,
      Nat.add_comm,Nat.add_left_comm]
  have hEq : S*high+low=value [p0,p1,p2,p3,p4] := by omega
  exact (divisionUnique (show 0<S by decide) hL hEq).1.symm

/-- Removing a high zero has no numerical effect; it cannot remove an inner
    place. This permits the C active-count trim without changing the quotient. -/
theorem trimHighZero (xs : List Nat) : value (xs++[0])=value xs := by
  induction xs with
  | nil => simp [value]
  | cons x xs ih => simp [value,ih]

theorem topWidthBound (x t : Nat) (hx : x<B) (ht : 0<t)
    (hl : 2^(t-1)≤x) : t≤32 := by
  refine Decidable.byContradiction fun h => ?_
  have he : 32≤t-1 := by omega
  have hp := powExponentMono (a:=2) (by decide) he
  change B≤2^(t-1) at hp
  omega

/-- The guarded bit-count multiply/add cannot overflow. n≥1 validates
    n−1, top≤limit validates limit−top. -/
theorem bitCountGuard (n top limit : Nat)
    (hn : 1≤n) (ht0 : 1≤top) (ht : top≤32) (htl : top≤limit)
    (hg : n-1≤(limit-top)/32) :
    1≤32*(n-1)+top ∧ 32*(n-1)+top≤limit := by
  have hm := Nat.mul_le_mul_left 32 hg
  have hi := divIdentity (limit-top) 32
  omega

/-- The input and text extent checks are facts about requested sizes only.
    They assume ordinary valid allocations and do not prove such allocations
    exist. -/
theorem scratchSizeGuard (n limit : Nat) (hg : n≤limit/4) : 4*n≤limit := by
  have hm := Nat.mul_le_mul_left 4 hg
  have hi := divIdentity limit 4
  omega

theorem textSizeGuard (u sizeMax ptrMax : Nat)
    (hs : u<sizeMax) (hp : u<ptrMax) :
    u+1≤sizeMax ∧ u+1≤ptrMax := by omega

theorem outputWriteGuard (u d h : Nat)
    (hu : d≤u) (hh : h<d) :
    1≤u-h ∧ u-h-1<u := by omega

theorem finalMoveLength (u d : Nat) (h : d≤u) (hslack : u≤d+1) :
    u-d≤1 ∧ (u+1)-(u-d)=d+1 ∧ d+1≤u+1 := by omega

-- These are COMPUTATION statements for review; the author did NOT run Lean.
example : decimal [0]=[0] := by decide
example : decimal [1]=[1] := by decide
example : decimal [9]=[9] := by decide
example : decimal [10]=[1,0] := by decide
example : decimal [999999999]=[9,9,9,9,9,9,9,9,9] := by decide
example : decimal [1000000000]=[1,0,0,0,0,0,0,0,0,0] := by decide
example : decimal [1000000001]=[1,0,0,0,0,0,0,0,0,1] := by decide
example : decimal [4294967295]=[4,2,9,4,9,6,7,2,9,5] := by decide
example : decimal [0,1]=[4,2,9,4,9,6,7,2,9,6] := by decide
example : decimal [2808348673,232830643]=
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1] := by decide

end LoomDecimal0271
