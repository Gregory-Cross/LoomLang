import Lean
/-!
PROPOSED paper Lean 4 (core only); not compiled.
Natural-number mathematics; no native C, allocation, event or payment theorem.
The words/value definitions reproduce the elementary recursion of card 0250;
that card's unlisted Lean source has not been opened.
-/
namespace Dot0263

def B : Nat := 4294967296
def value : List Nat → Nat
  | [] => 0
  | d :: ds => d + B * value ds
def words : List Nat → Prop
  | [] => True
  | d :: ds => d < B ∧ words ds

def at0 : List Nat → Nat → Nat
  | [], _ => 0
  | d :: _, 0 => d
  | _ :: ds, k+1 => at0 ds k
def hd0 (xs : List Nat) := at0 xs 0
def tl0 : List Nat → List Nat
  | [] => []
  | _ :: xs => xs
def zeros : Nat → List Nat
  | 0 => []
  | k+1 => 0 :: zeros k
def low : Nat → List Nat → List Nat
  | 0, _ => []
  | k+1, xs => hd0 xs :: low k (tl0 xs)
def drop : Nat → List Nat → List Nat
  | 0, xs => xs
  | k+1, xs => drop k (tl0 xs)

-- General radix is used only for digit lists. At B its value is value above.
def eval (b : Nat) : List Nat → Nat
  | [] => 0
  | d :: ds => d + b * eval b ds
def digits (b : Nat) : List Nat → Prop
  | [] => True
  | d :: ds => d < b ∧ digits b ds

/-- B is the chosen 32-bit radix; the widened bound is its square.
    Closed numeral equations are computed, not hypotheses about C. -/
theorem base_eq : B = 2^32 := by decide
theorem base_pos : 0 < B := by decide
theorem base_sq : B*B = 2^64 := by decide

/-- The generic evaluation agrees with the reproduced word definitions.
    Induction expands the identical empty and cons clauses. -/
theorem eval_word (xs : List Nat) : eval B xs = value xs := by
  induction xs with
  | nil => rfl
  | cons d ds ih => simp only [eval,value,ih]
theorem digits_word (xs : List Nat) : digits B xs ↔ words xs := by
  induction xs with
  | nil => rfl
  | cons d ds ih => simp only [digits,words,ih]

/-- Euclidean split is the only division lemma used below.
    The two inequalities Dq≤x<D(q+1) identify q; cancellation gives r.
    If core names differ use Nat.mod_add_div and monotonicity of multiplication
    to show that neither candidate quotient can be strictly larger. -/
theorem euclid (x D q r : Nat) (hD : 0<D) (hr : r<D)
    (hx : x=D*q+r) : x/D=q ∧ x%D=r := by
  have hl : q*D ≤ x := by
    rw [hx, Nat.mul_comm q D]
    exact Nat.le_add_right _ _
  have hu : x < (q+1)*D := by
    rw [hx,Nat.add_mul,Nat.one_mul,Nat.mul_comm q D]
    exact Nat.add_lt_add_left hr _
  have hq1 := (Nat.le_div_iff_mul_le hD).2 hl
  have hq2 := (Nat.div_lt_iff_lt_mul hD).2 hu
  have hq : q = x/D := Nat.le_antisymm hq1 (Nat.le_of_lt_succ hq2)
  have hm := Nat.mod_add_div x D
  rw [← hq] at hm
  have hh : D*q+x%D=D*q+r := by
    calc
      D*q+x%D = x%D+D*q := Nat.add_comm _ _
      _ = x := hm
      _ = D*q+r := hx
  exact ⟨hq.symm, Nat.add_left_cancel hh⟩

/-- A value with a low digit d and tail v has quotient v and remainder d.
    The radix factor and the admitted digit bound give the Euclidean split. -/
theorem consDiv (b d v : Nat) (hb : 0<b) (hd : d<b) :
    (d+b*v)/b=v ∧ (d+b*v)%b=d :=
  euclid _ b v d hb hd (Nat.add_comm _ _)

/-- Any bounded radix digit list is smaller than its positional capacity.
    The inductive upper bound on the tail is < b^len, so adding d<b
    still keeps d+b*tail strictly below b*b^len. -/
theorem evalBound (b : Nat) (hb : 0<b) (xs : List Nat)
    (h : digits b xs) : eval b xs < b^xs.length := by
  induction xs with
  | nil => simp only [eval,List.length_nil,Nat.pow_zero]; decide
  | cons d ds ih =>
    have hd : d<b := h.1
    have hv := ih h.2
    have hh : eval b ds + 1 ≤ b^ds.length := Nat.succ_le_of_lt hv
    calc
      eval b (d::ds) = d + b*eval b ds := rfl
      _ < b + b*eval b ds := Nat.add_lt_add_right hd _
      _ = b*(eval b ds+1) := by rw [Nat.mul_add,Nat.mul_one,Nat.add_comm]
      _ ≤ b*b^ds.length := Nat.mul_le_mul_left b hh
      _ = b^(d::ds).length := by simp only [List.length_cons,Nat.pow_succ,Nat.mul_comm]

/-- Joining digit lists multiplies the value of the second by the first's capacity.
    This is the algebraic justification for whole-word shifts and bit flattening. -/
theorem evalAppend (b : Nat) (xs ys : List Nat) :
    eval b (xs++ys) = eval b xs + b^xs.length * eval b ys := by
  induction xs with
  | nil => simp [eval]
  | cons d ds ih =>
    simp only [List.cons_append,eval,List.length_cons,Nat.pow_succ,ih,Nat.mul_add]
    ac_rfl

/-- Zero lists are bounded and carry no value.
    They can pad either an input or a private destination without changing
    the mathematical integer if appended above existing digits. -/
theorem zerosFacts (b k : Nat) (hb : 0<b) :
    (zeros k).length=k ∧ eval b (zeros k)=0 ∧ digits b (zeros k) := by
  induction k with
  | zero => exact ⟨rfl,rfl,True.intro⟩
  | succ k ih =>
    exact ⟨by simp only [zeros,List.length_cons,ih.1],
           by simp only [zeros,eval,ih.2.1,Nat.mul_zero,Nat.add_zero],
           ⟨hb,ih.2.2⟩⟩

/-- Head/clipped selectors stay bounded, including an absent word read as 0.
    The empty case uses positivity; the cons case selects one admitted digit. -/
theorem atBound (b : Nat) (hb : 0<b) (xs : List Nat) (h : digits b xs) (i : Nat) :
    at0 xs i < b := by
  induction xs generalizing i with
  | nil => exact hb
  | cons d ds ih =>
    cases i with
    | zero => exact h.1
    | succ k => exact ih h.2 k

/-- A fixed-length clipped-and-padded prefix really has n digits.
    Low digits are selected in order; missing tail positions are zero. -/
theorem lowLength (n : Nat) (xs : List Nat) :
    (low n xs).length=n := by
  induction n generalizing xs with
  | zero => rfl
  | succ n ih => simp only [low,List.length_cons,ih]

theorem lowDigits (b n : Nat) (hb : 0<b) (xs : List Nat) (hw : digits b xs) :
    digits b (low n xs) := by
  induction n generalizing xs with
  | zero => exact True.intro
  | succ n ih =>
    cases xs with
    | nil => exact ⟨hb,ih [] True.intro⟩
    | cons x xs => exact ⟨hw.1,ih xs hw.2⟩

/-- Positional evaluation decomposes into a discarded suffix times capacity
    and a bounded low prefix. Induction separates precisely one new digit. -/
theorem evalHead (b : Nat) (xs : List Nat) :
    eval b xs=hd0 xs+b*eval b (tl0 xs) := by
  cases xs <;> simp [eval,hd0,at0,tl0]

theorem lowDropSplit (b n : Nat) (xs : List Nat) :
    eval b xs = b^n * eval b (drop n xs) + eval b (low n xs) := by
  induction n generalizing xs with
  | zero => simp [drop,low,eval]
  | succ n ih =>
    calc
      eval b xs = hd0 xs+b*eval b (tl0 xs) := evalHead b xs
      _ = hd0 xs+b*(b^n*eval b (drop n (tl0 xs))+eval b (low n (tl0 xs))) :=
        congrArg (fun v => hd0 xs+b*v) (ih (tl0 xs))
      _ = b^(n+1)*eval b (drop (n+1) xs)+eval b (low (n+1) xs) := by
        simp only [drop,low,eval,Nat.pow_succ,Nat.mul_add]
        ac_rfl

/-- A fixed prefix is exactly the remainder modulo its capacity.
    If all value fits, it leaves the integer unchanged. -/
theorem lowMod (b n : Nat) (hb : 0<b) (xs : List Nat)
    (hw : digits b xs) :
    eval b (low n xs)=eval b xs % b^n ∧
    eval b (drop n xs)=eval b xs / b^n := by
  have hp : 0<b^n := Nat.pow_pos hb
  have hr := evalBound b hb (low n xs) (lowDigits b n hb xs hw)
  rw [lowLength] at hr
  obtain ⟨hq,hr'⟩ := euclid (eval b xs) (b^n) (eval b (drop n xs))
    (eval b (low n xs)) hp hr (lowDropSplit b n xs)
  exact ⟨hr'.symm,hq.symm⟩

theorem lowFits (b n : Nat) (hb : 0<b) (xs : List Nat)
    (hw : digits b xs) (h : eval b xs < b^n) :
    eval b (low n xs)=eval b xs := by
  rw [(lowMod b n hb xs hw).1,Nat.mod_eq_of_lt h]

/-- A selector at index j in a fixed prefix gives the same digit if j<n.
    The recursive head/tail representation matches writing one position at a time. -/
theorem lowAt (n j : Nat) (xs : List Nat) (h : j<n) :
    at0 (low n xs) j=at0 xs j := by
  induction n generalizing j xs with
  | zero => exact (Nat.not_lt_zero _ h).elim
  | succ n ih =>
    cases j with
    | zero => rfl
    | succ j =>
      have hj := Nat.lt_of_succ_lt_succ h
      cases xs with
      | nil => exact ih j [] hj
      | cons x xs => exact ih j xs hj

theorem atOutside (xs : List Nat) (i : Nat) (h : xs.length≤i) :
    at0 xs i=0 := by
  induction xs generalizing i with
  | nil => rfl
  | cons x xs ih =>
    cases i with
    | zero => exact (Nat.not_lt_zero _ (Nat.lt_of_lt_of_le (Nat.zero_lt_succ _) h)).elim
    | succ i => exact ih i (Nat.le_of_succ_le_succ h)

/-- A radix digit at position i is the remainder of the divided value.
    Use the radix split on the selected suffix, including absent suffix zero. -/
theorem dropHead (b n : Nat) (hb : 0<b) (xs : List Nat)
    (hw : digits b xs) :
    eval b (drop n xs) % b=at0 xs n := by
  induction n generalizing xs with
  | zero =>
    cases xs with
    | nil => simp [drop,eval,at0]
    | cons x xs => exact (consDiv b x (eval b xs) hb hw.1).2
  | succ n ih =>
    cases xs with
    | nil => exact ih [] True.intro
    | cons x xs => exact ih xs hw.2

theorem atEval (b i : Nat) (hb : 0<b) (xs : List Nat)
    (hw : digits b xs) : (eval b xs/b^i)%b=at0 xs i := by
  rw [← (lowMod b i hb xs hw).2]
  exact dropHead b i hb xs hw

/-- Fixed radix expansion of a natural, lowest first. It does not assume
    the number fits; the proof identifies its residue and exact length. -/
def unfoldDigits (b : Nat) : Nat → Nat → List Nat
  | 0, _ => []
  | n+1, x => x%b :: unfoldDigits b n (x/b)

theorem unfoldLength (b n x : Nat) :
    (unfoldDigits b n x).length=n := by
  induction n generalizing x with
  | zero => rfl
  | succ n ih => simp only [unfoldDigits,List.length_cons,ih]

theorem unfoldDigitsBound (b n x : Nat) (hb : 0<b) :
    digits b (unfoldDigits b n x) := by
  induction n generalizing x with
  | zero => exact True.intro
  | succ n ih => exact ⟨Nat.mod_lt _ hb,ih _⟩

/-- Splitting by b recursively and quotient by b^n agree.
    Core Nat.div_div_eq_div_mul is used; its alternative proof is to split
    x=bq+r and q=Du+v, then use the explicit euclid lemma on x=bDu+bv+r. -/
theorem unfoldValue (b n x : Nat) (hb : 0<b) :
    eval b (unfoldDigits b n x)=x%b^n := by
  induction n generalizing x with
  | zero => simp [unfoldDigits,eval]
  | succ n ih =>
    let D := b^n
    let q := x/b
    let r := x%b
    have hd : 0<D := Nat.pow_pos hb
    have hr : r<b := Nat.mod_lt _ hb
    have hr2 : q%D<D := Nat.mod_lt _ hd
    have hrr : r+b*(q%D)<b*D := by
      calc
        r+b*(q%D) < b+b*(q%D) := Nat.add_lt_add_right hr _
        _ = b*(q%D+1) := by rw [Nat.mul_add,Nat.mul_one,Nat.add_comm]
        _ ≤ b*D := Nat.mul_le_mul_left _ (Nat.succ_le_of_lt hr2)
    have he : x=(b*D)*(q/D)+(r+b*(q%D)) := by
      calc
        x = r+b*q := (Nat.mod_add_div x b).symm
        _ = r+b*(q%D+D*(q/D)) := by rw [Nat.mod_add_div]
        _ = (b*D)*(q/D)+(r+b*(q%D)) := by rw [Nat.mul_add]; ac_rfl
    have hmod := (euclid x (b*D) (q/D) (r+b*(q%D)) (Nat.mul_pos hb hd) hrr he).2
    change r+b*eval b (unfoldDigits b n q)=x%b^(n+1)
    rw [ih,Nat.pow_succ,Nat.mul_comm D b,hmod]

theorem unfoldFits (b n x : Nat) (hb : 0<b) (hx : x<b^n) :
    eval b (unfoldDigits b n x)=x := by
  rw [unfoldValue b n x hb,Nat.mod_eq_of_lt hx]

/-- Every existing low digit has the appropriate positional formula.
    Induction differentiates the low residue from the remaining quotient.
    Core division associativity can instead be proved with euclid as above. -/
theorem unfoldAt (b n i x : Nat) (hi : i<n) :
    at0 (unfoldDigits b n x) i=(x/b^i)%b := by
  induction n generalizing i x with
  | zero => exact (Nat.not_lt_zero _ hi).elim
  | succ n ih =>
    cases i with
    | zero => simp [unfoldDigits,at0]
    | succ i =>
      have h := ih i (x/b) (Nat.lt_of_succ_lt_succ hi)
      change at0 (unfoldDigits b n (x/b)) i=(x/b^(i+1))%b
      rw [h,Nat.div_div_eq_div_mul,Nat.pow_succ,Nat.mul_comm b (b^i)]

/-- The flat binary list has 32 digits per limb, exact value, and bits 0/1.
    Each 32-digit block evaluates to its word because the word is < B.
    The append equation and radix conversion give the induction. -/
def flatten : List Nat → List Nat
  | [] => []
  | d::ds => unfoldDigits 2 32 d ++ flatten ds

theorem flattenFacts (xs : List Nat) (hw : words xs) :
    (flatten xs).length=32*xs.length ∧ digits 2 (flatten xs) ∧
    eval 2 (flatten xs)=value xs := by
  have h2 : 0<2 := by decide
  have appBound : ∀ (as bs : List Nat), digits 2 as → digits 2 bs → digits 2 (as++bs) := by
    intro as bs ha hb
    induction as with
    | nil => exact hb
    | cons a as ih => exact ⟨ha.1, ih ha.2⟩
  induction xs with
  | nil => exact ⟨rfl,True.intro,rfl⟩
  | cons d ds ih =>
    obtain ⟨hl,hd,hv⟩ := ih hw.2
    have hlen := unfoldLength 2 32 d
    have hword : d<2^32 := by rw [←base_eq]; exact hw.1
    exact ⟨by simp only [flatten,List.length_append,hlen,hl,List.length_cons,Nat.mul_succ,Nat.add_comm],
           appBound _ _ (unfoldDigitsBound 2 32 d h2) hd,
           by simp only [flatten,evalAppend,hlen,hv,unfoldFits 2 32 d h2 hword,←base_eq,value]⟩

def bit (x i : Nat) := (x/2^i)%2
theorem bitBound (x i : Nat) : bit x i<2 := Nat.mod_lt _ (by decide)

/-- Selecting an index below the first list's length ignores the appended list.
    Above that boundary the index is relative to the second list. -/
theorem atAppendLeft (xs ys : List Nat) (i : Nat) (h : i<xs.length) :
    at0 (xs++ys) i=at0 xs i := by
  induction xs generalizing i with
  | nil => exact (Nat.not_lt_zero _ h).elim
  | cons x xs ih =>
    cases i with
    | zero => rfl
    | succ i => exact ih i (Nat.lt_of_succ_lt_succ h)
theorem atAppendRight (xs ys : List Nat) (i : Nat) :
    at0 (xs++ys) (xs.length+i)=at0 ys i := by
  induction xs with
  | nil => simp [at0]
  | cons x xs ih =>
    have he : (x::xs).length+i=(xs.length+i)+1 := by
      simp only [List.length_cons]; ac_rfl
    rw [he]
    exact ih

/-- Indexing the flattening at 32*j+i reads bit i of word j.
    When j is outside the list, both sides are zero; the j induction advances
    by one 32-bit block. -/
theorem flatAt (xs : List Nat) (j i : Nat) (hi : i<32) :
    at0 (flatten xs) (32*j+i)=bit (at0 xs j) i := by
  induction j generalizing xs with
  | zero =>
    cases xs with
    | nil => simp [flatten,at0,bit]
    | cons x xs =>
      have h : i<(unfoldDigits 2 32 x).length := by rw [unfoldLength]; exact hi
      simp only [Nat.mul_zero,Nat.zero_add,flatten,at0]
      rw [atAppendLeft _ _ _ h]
      exact unfoldAt 2 32 i x hi
  | succ j ih =>
    cases xs with
    | nil => simp [flatten,at0,bit]
    | cons x xs =>
      have he : 32*(j+1)+i=(unfoldDigits 2 32 x).length+(32*j+i) := by
        rw [unfoldLength,Nat.mul_succ]; ac_rfl
      rw [he]
      change at0 (unfoldDigits 2 32 x ++ flatten xs)
        ((unfoldDigits 2 32 x).length+(32*j+i))=bit (at0 xs j) i
      rw [atAppendRight]
      exact ih xs

/-- The key bridge between words and mathematical binary columns.
    It holds for all j, including padded absent high words. -/
theorem wordBit (xs : List Nat) (hw : words xs) (j i : Nat) (hi : i<32) :
    bit (value xs) (32*j+i)=bit (at0 xs j) i := by
  obtain ⟨_,hd,hv⟩ := flattenFacts xs hw
  rw [←hv]
  change (eval 2 (flatten xs)/2^(32*j+i))%2=bit (at0 xs j) i
  rw [atEval 2 _ (by decide) _ hd]
  exact flatAt xs j i hi

/- Boolean words, emitted to the exact measured word count. -/
inductive Op where
  | band | bor | bxor | bdiff
  deriving DecidableEq
-- bdiff is a mathematical finite-set operation; there is no fourth C row.
def boolOp : Op → Nat → Nat → Nat
  | .band, a, b => a*b
  | .bor, a, b => max a b
  | .bxor, a, b => (a+b)%2
  | .bdiff, a, b => a*(1-b)

/-- Boolean operations on digits stay digits; each preserves 0 on (0,0).
    There are exactly four input pairs, distinguished by the strict bounds. -/
theorem bitCases (a : Nat) (h : a<2) : a=0 ∨ a=1 := by
  cases a with
  | zero => exact Or.inl rfl
  | succ k =>
    have hk : k<1 := Nat.lt_of_succ_lt_succ h
    cases k with
    | zero => exact Or.inr rfl
    | succ k => exact (Nat.not_lt_zero _ (Nat.lt_of_succ_lt_succ hk)).elim

theorem boolBound (o : Op) (a b : Nat) (ha : a<2) (hb : b<2) :
    boolOp o a b<2 := by
  rcases bitCases a ha with rfl | rfl <;>
    rcases bitCases b hb with rfl | rfl <;>
      cases o <;> decide

theorem boolZero (o : Op) : boolOp o 0 0=0 := by cases o <;> decide

/-- The bitwise map computes exactly n columns of x and y.
    The two natural quotient streams zero-extend without a fixed operand length. -/
def combineBits (o : Op) : Nat → Nat → Nat → List Nat
  | 0, _, _ => []
  | n+1, x, y => boolOp o (x%2) (y%2) :: combineBits o n (x/2) (y/2)

theorem combineFacts (o : Op) (n x y : Nat) :
    (combineBits o n x y).length=n ∧ digits 2 (combineBits o n x y) := by
  induction n generalizing x y with
  | zero => exact ⟨rfl,True.intro⟩
  | succ n ih =>
    obtain ⟨hl,hd⟩ := ih (x/2) (y/2)
    exact ⟨by simp only [combineBits,List.length_cons,hl],
           ⟨boolBound o _ _ (Nat.mod_lt _ (by decide)) (Nat.mod_lt _ (by decide)),hd⟩⟩

theorem combineAt (o : Op) (n i x y : Nat) (hi : i<n) :
    at0 (combineBits o n x y) i=boolOp o (bit x i) (bit y i) := by
  induction n generalizing i x y with
  | zero => exact (Nat.not_lt_zero _ hi).elim
  | succ n ih =>
    cases i with
    | zero => simp [combineBits,at0,bit]
    | succ k =>
      have h := ih k (x/2) (y/2) (Nat.lt_of_succ_lt_succ hi)
      change at0 (combineBits o n (x/2) (y/2)) k =
        boolOp o (bit x (k+1)) (bit y (k+1))
      rw [h]
      simp only [bit,Nat.div_div_eq_div_mul,Nat.pow_succ,Nat.mul_comm 2 (2^k)]

def wordOp (o : Op) (x y : Nat) : Nat := eval 2 (combineBits o 32 x y)

/-- Every uint32_t result is represented by exactly 32 bits at most.
    The local operation's value has the input Boolean digit at each index. -/
theorem wordOpBound (o : Op) (x y : Nat) : wordOp o x y<B := by
  rw [base_eq]
  unfold wordOp
  obtain ⟨hl,hw⟩ := combineFacts o 32 x y
  have h := evalBound 2 (by decide) _ hw
  rw [hl] at h
  exact h
theorem wordOpBit (o : Op) (x y i : Nat) (hi : i<32) :
    bit (wordOp o x y) i=boolOp o (bit x i) (bit y i) := by
  unfold wordOp bit
  rw [atEval 2 i (by decide) _ (combineFacts o 32 x y).2]
  exact combineAt o 32 i x y hi

/-- The C emission loop (L153–159): one word per destination, absent limbs zero.
    Length is the successful externally measured cap, not an integer bit width. -/
def emitBin (o : Op) : Nat → List Nat → List Nat → List Nat
  | 0, _, _ => []
  | n+1, xs, ys => wordOp o (hd0 xs) (hd0 ys) :: emitBin o n (tl0 xs) (tl0 ys)

theorem emitBinFacts (o : Op) (n : Nat) (xs ys : List Nat) :
    (emitBin o n xs ys).length=n ∧ words (emitBin o n xs ys) := by
  induction n generalizing xs ys with
  | zero => exact ⟨rfl,True.intro⟩
  | succ n ih =>
    obtain ⟨hl,hw⟩ := ih (tl0 xs) (tl0 ys)
    exact ⟨by simp only [emitBin,List.length_cons,hl],⟨wordOpBound o _ _,hw⟩⟩

theorem emitBinAt (o : Op) (n j : Nat) (xs ys : List Nat) (hj : j<n) :
    at0 (emitBin o n xs ys) j=wordOp o (at0 xs j) (at0 ys j) := by
  induction n generalizing j xs ys with
  | zero => exact (Nat.not_lt_zero _ hj).elim
  | succ n ih =>
    cases j with
    | zero => rfl
    | succ j =>
      have h := Nat.lt_of_succ_lt_succ hj
      cases xs <;> cases ys <;> exact ih j _ _ h

/-- Main bitwise theorem: every emitted column equals the prescribed column.
    The word-index decomposition plus wordBit connects it to natural value.
    No carry goes between words or between bits. -/
theorem emitColumn (o : Op) (n j i : Nat) (xs ys : List Nat)
    (hx : words xs) (hy : words ys) (hj : j<n) (hi : i<32) :
    bit (value (emitBin o n xs ys)) (32*j+i) =
      boolOp o (bit (value xs) (32*j+i)) (bit (value ys) (32*j+i)) := by
  rw [wordBit _ (emitBinFacts o n xs ys).2 j i hi,emitBinAt o n j xs ys hj,
      wordOpBit o _ _ i hi,wordBit xs hx j i hi,wordBit ys hy j i hi]

/-- Decompose any bit index into a word quotient/remainder.
    If k is below the allocated capacity, its word index is in range. -/
theorem indexSplit (k : Nat) : 32*(k/32)+k%32=k := by
  calc
    32*(k/32)+k%32=k%32+32*(k/32) := Nat.add_comm _ _
    _ = k := Nat.mod_add_div _ _
theorem indexWord (k n : Nat) (h : k<32*n) : k/32<n := by
  apply (Nat.div_lt_iff_lt_mul (by decide : 0<32)).2
  rw [Nat.mul_comm n 32]
  exact h

/-- Fixed short output is correct when the funded width establishes omitted
    columns are zero. This is the explicit size measurement premise,
    discharged by widthScanZero below, not a claim for fabricated plans. -/
theorem emitAllBits (o : Op) (xs ys : List Nat) (n : Nat)
    (hx : words xs) (hy : words ys)
    (hzero : ∀ k, 32*n≤k →
      boolOp o (bit (value xs) k) (bit (value ys) k)=0) :
    ∀ k, bit (value (emitBin o n xs ys)) k =
      boolOp o (bit (value xs) k) (bit (value ys) k) := by
  intro k
  by_cases h : k<32*n
  · have hh := emitColumn o n (k/32) (k%32) xs ys hx hy (indexWord k n h)
      (Nat.mod_lt _ (by decide))
    rw [indexSplit] at hh
    exact hh
  · have hge : 32*n≤k := Nat.le_of_not_gt h
    have hb := hzero k hge
    have hj : n≤k/32 := by
      apply (Nat.le_div_iff_mul_le (by decide : 0<32)).2
      rw [Nat.mul_comm n 32]; exact hge
    have hw := wordBit _ (emitBinFacts o n xs ys).2 (k/32) (k%32)
      (Nat.mod_lt _ (by decide))
    have hout := atOutside (emitBin o n xs ys) (k/32) (by
      rw [(emitBinFacts o n xs ys).1]; exact hj)
    rw [indexSplit,hout] at hw
    simp only [bit,Nat.zero_div,Nat.zero_mod] at hw
    exact hw.trans hb.symm

/-- Measure the top nonzero column, downward, with width-one zero convention.
    This models the mathematical control at C L133–140. -/
def scanWidth (f : Nat → Nat) : Nat → Nat
  | 0 => 1
  | n+1 => if f n=0 then scanWidth f n else n+1

theorem scanPositive (f : Nat→Nat) (n : Nat) : 0<scanWidth f n := by
  induction n with
  | zero => decide
  | succ n ih =>
    unfold scanWidth
    split
    · exact ih
    · exact Nat.zero_lt_succ _

theorem scanBound (f : Nat→Nat) (n : Nat) :
    scanWidth f n ≤ max 1 n := by
  induction n with
  | zero => decide
  | succ n ih =>
    unfold scanWidth
    split
    · exact Nat.le_trans ih (Nat.max_le.2 ⟨Nat.le_max_left _ _,
        Nat.le_trans (Nat.le_succ n) (Nat.le_max_right _ _)⟩)
    · exact Nat.le_max_right _ _

/-- If every column above the scan's start range is zero, all columns at or
    above the returned width are zero. A nonzero column terminates immediately;
    a zero column extends the inductive verified-zero range by one. -/
theorem scanWidthZero (f : Nat→Nat) (n : Nat)
    (hz : ∀ j, n≤j → f j=0) :
    ∀ j, scanWidth f n≤j → f j=0 := by
  induction n with
  | zero => intro j hj; exact hz _ (Nat.zero_le _)
  | succ n ih =>
    by_cases h : f n=0
    · have hz' : ∀ j, n≤j → f j=0 := by
        intro j hj
        by_cases he : n=j
        · exact he ▸ h
        · exact hz j (Nat.succ_le_of_lt (Nat.lt_of_le_of_ne hj he))
      intro j hj
      have hh : scanWidth f (n+1)=scanWidth f n := by simp [scanWidth,h]
      rw [hh] at hj
      exact ih hz' j hj
    · intro j hj
      have hh : scanWidth f (n+1)=n+1 := by simp [scanWidth,h]
      rw [hh] at hj
      exact hz j hj

/-- A measured width greater than one has a nonzero digit at c−1.
    The width-one case deliberately permits zero as well as one. -/
theorem scanTop (f : Nat→Nat) (n : Nat)
    (h : 1<scanWidth f n) : f (scanWidth f n-1)≠0 := by
  induction n with
  | zero => exact (Nat.lt_irrefl 1 h).elim
  | succ n ih =>
    by_cases hz : f n=0
    · simp only [scanWidth,if_pos hz] at h ⊢
      exact ih h
    · simp [scanWidth,hz]

/-- K(c) is ceil(c/32) for positive c. Its preceding endpoint is strictly
    below c, and its upper endpoint covers c. The host still has to allocate. -/
def cap (c : Nat) := (c-1)/32+1

theorem capFacts (c : Nat) (hc : 0<c) :
    0<cap c ∧ 32*(cap c-1)<c ∧ c≤32*cap c := by
  let k := (c-1)/32
  let r := (c-1)%32
  have hr : r<32 := Nat.mod_lt _ (by decide)
  have he : c=32*k+r+1 := by
    have h1 : r+32*k=c-1 := Nat.mod_add_div (c-1) 32
    calc
      c = (c-1)+1 := (Nat.sub_add_cancel hc).symm
      _ = r+32*k+1 := congrArg (fun z => z+1) h1.symm
      _ = 32*k+r+1 := by ac_rfl
  change 0<k+1 ∧ 32*((k+1)-1)<c ∧ c≤32*(k+1)
  refine ⟨Nat.zero_lt_succ _,?_,?_⟩
  · rw [Nat.add_sub_cancel,he]
    calc
      32*k < 32*k+1 := Nat.lt_succ_self _
      _ ≤ 32*k+r+1 := Nat.add_le_add_right (Nat.le_add_right _ _) _
  · rw [he,Nat.mul_succ, Nat.add_assoc]
    exact Nat.add_le_add_left (Nat.succ_le_of_lt hr) _

theorem capacityIndex (c j : Nat) (hc : 0<c) (hj : 32*j<c) :
    j<cap c := by
  by_cases h : j<cap c
  · exact h
  · have hge : cap c≤j := Nat.le_of_not_gt h
    have hh := Nat.mul_le_mul_left 32 hge
    exact (Nat.not_lt_of_ge (Nat.le_trans (capFacts c hc).2.2 hh)) hj

/-- Combining exact sizing with emission: even if cap is shorter than both
    input arrays, no high result bit is discarded by the selected word count. -/
theorem measuredBin (o : Op) (xs ys : List Nat) (hx : words xs) (hy : words ys)
    (R : Nat) (hz : ∀ k, R≤k →
      boolOp o (bit (value xs) k) (bit (value ys) k)=0) :
    ∀ k, bit (value (emitBin o
      (cap (scanWidth (fun i => boolOp o (bit (value xs) i) (bit (value ys) i)) R))
      xs ys)) k=boolOp o (bit (value xs) k) (bit (value ys) k) := by
  let f := fun i => boolOp o (bit (value xs) i) (bit (value ys) i)
  let c := scanWidth f R
  have hc : 0<c := scanPositive f R
  have hz' := scanWidthZero f R hz
  exact emitAllBits o xs ys (cap c) hx hy (fun k h => hz' k
    (Nat.le_trans (capFacts c hc).2.2 h))

-- Shifts. Each recurrence is a closed integer identity before word truncation.
def limbFactor (r : Nat) := 2^r
def limbComplement (r : Nat) := 2^(32-r)

theorem factors (r : Nat) (hr : r≤32) :
    0<limbFactor r ∧ 0<limbComplement r ∧
    limbFactor r * limbComplement r = B := by
  refine ⟨Nat.pow_pos (by decide),Nat.pow_pos (by decide),?_⟩
  unfold limbFactor limbComplement
  rw [←Nat.pow_add,Nat.add_comm r (32-r),Nat.sub_add_cancel hr,←base_eq]

theorem shiftFactor (q r : Nat) :
    B^q*2^r = 2^(32*q+r) := by
  rw [base_eq, ←Nat.pow_mul, ←Nat.pow_add]

/-- Split one shifted word into its two radix digits.
    This is the exact arithmetic form of the C shift and carry. -/
theorem leftSplit (F D x : Nat) (he : F*D=B) :
    x*F=(x%D)*F+B*(x/D) := by
  calc
    x*F=((x%D)+D*(x/D))*F :=
      congrArg (fun z => z*F) (Nat.mod_add_div x D).symm
    _ = (x%D)*F+(F*D)*(x/D) := by rw [Nat.add_mul]; ac_rfl
    _ = (x%D)*F+B*(x/D) := by rw [he]

theorem quotientBound (x F D : Nat) (h : x<F*D) (hD : 0<D) :
    x/D<F := (Nat.div_lt_iff_lt_mul hD).2 h

/-- With a carry below F, a low residual below D yields a bounded digit.
    Its maximum is (D−1)F+(F−1)=B−1. -/
theorem carryBound (F D x h : Nat) (he : F*D=B)
    (hd : 0<D) (hh : h<F) : (x%D)*F+h<B := by
  calc
    (x%D)*F+h < (x%D)*F+F := Nat.add_lt_add_left hh _
    _ = ((x%D)+1)*F := by rw [Nat.add_mul,Nat.one_mul]
    _ ≤ D*F := Nat.mul_le_mul_right F (Nat.succ_le_of_lt (Nat.mod_lt _ hd))
    _ = B := by rw [Nat.mul_comm,he]

def leftCarry (F D : Nat) : List Nat → Nat → List Nat
  | [], h => [h]
  | x::xs,h => ((x%D)*F+h)::leftCarry F D xs (x/D)

theorem leftValue (F D : Nat) (xs : List Nat) (h : Nat) (he : F*D=B) :
    value (leftCarry F D xs h)=value xs*F+h := by
  induction xs generalizing h with
  | nil => simp [leftCarry,value]
  | cons x xs ih =>
    calc
      value (leftCarry F D (x::xs) h) =
          (x%D*F+h)+B*(value xs*F+x/D) := by simp only [leftCarry,value,ih]
      _ = (x%D*F+B*(x/D))+B*(value xs*F)+h := by
        rw [Nat.mul_add]; ac_rfl
      _ = (x+B*value xs)*F+h := by
        rw [←leftSplit F D x he,Nat.add_mul]; ac_rfl
      _ = value (x::xs)*F+h := rfl

theorem leftWords (F D : Nat) (xs : List Nat) (h : Nat)
    (he : F*D=B) (hF : 0<F) (hD : 0<D) (hx : words xs) (hh : h<F) :
    words (leftCarry F D xs h) := by
  have hb : F≤B := by
    calc
      F=F*1 := by simp
      _ ≤ F*D := Nat.mul_le_mul_left _ hD
      _ = B := he
  induction xs generalizing h with
  | nil => exact ⟨Nat.lt_of_lt_of_le hh hb,True.intro⟩
  | cons x xs ih =>
    have hq : x/D<F := quotientBound x F D (by rw [he]; exact hx.1) hD
    exact ⟨carryBound F D x h he hD hh, ih _ hx.2 hq⟩

theorem leftAtHead (F D h : Nat) (xs : List Nat) :
    at0 (leftCarry F D xs h) 0 = (at0 xs 0 % D)*F+h := by
  cases xs <;> simp [at0,leftCarry]

/-- C's second contribution refers only to the preceding source limb.
    At the high endpoint the extra carry is returned; beyond it all reads are 0. -/
theorem leftAtTail (F D : Nat) (xs : List Nat) (h k : Nat) :
    at0 (leftCarry F D xs h) (k+1)
      =(at0 xs (k+1)%D)*F+at0 xs k/D := by
  induction k generalizing xs h with
  | zero =>
    cases xs with
    | nil => simp [at0,leftCarry]
    | cons x xs => exact leftAtHead F D (x/D) xs
  | succ k ih =>
    cases xs with
    | nil => simp [at0,leftCarry]
    | cons x xs => exact ih xs (x/D)

theorem leftAligned (xs : List Nat) (hx : words xs) :
    leftCarry 1 B xs 0 = xs++[0] := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp [leftCarry,Nat.mod_eq_of_lt hx.1,Nat.div_eq_of_lt hx.1,ih hx.2]

def leftShift (xs : List Nat) (d : Nat) : List Nat :=
  zeros (d/32) ++ leftCarry (limbFactor (d%32)) (limbComplement (d%32)) xs 0

theorem leftShiftValue (xs : List Nat) (d : Nat) :
    value (leftShift xs d)=value xs*2^d := by
  have hr : d%32≤32 := Nat.le_of_lt (Nat.mod_lt _ (by decide))
  have he := (factors (d%32) hr).2.2
  have hd : 32*(d/32)+d%32=d := by
    rw [Nat.add_comm]; exact Nat.mod_add_div d 32
  unfold leftShift
  rw [←eval_word,evalAppend, (zerosFacts B (d/32) base_pos).1,
      (zerosFacts B (d/32) base_pos).2.1,eval_word,Nat.zero_add,
      leftValue _ _ _ _ he,Nat.add_zero,limbFactor]
  calc
    B^(d/32)*(value xs*2^(d%32)) = value xs*(B^(d/32)*2^(d%32)) := by ac_rfl
    _ = value xs*2^d := by rw [shiftFactor,hd]

theorem appendDigits (b : Nat) (xs ys : List Nat)
    (hx : digits b xs) (hy : digits b ys) : digits b (xs++ys) := by
  induction xs with
  | nil => exact hy
  | cons x xs ih => exact ⟨hx.1,ih hx.2⟩

theorem leftShiftWords (xs : List Nat) (d : Nat) (hx : words xs) :
    words (leftShift xs d) := by
  have hf := factors (d%32) (Nat.le_of_lt (Nat.mod_lt _ (by decide)))
  apply (digits_word _).1
  apply appendDigits B
  · exact (zerosFacts B (d/32) base_pos).2.2
  · exact (digits_word _).2 (leftWords _ _ _ 0 hf.2.2 hf.1 hf.2.1 hx hf.1)

/-- The right-shift recurrence reads the current and next source word. -/
def rightRest (F D : Nat) : List Nat → List Nat
  | [] => []
  | x::xs => (x/F+(hd0 xs%F)*D)::rightRest F D xs

theorem rightValueSplit (F D : Nat) (xs : List Nat) (he : F*D=B) :
    value xs=F*value (rightRest F D xs)+hd0 xs%F := by
  induction xs with
  | nil => simp [rightRest,value,hd0,at0]
  | cons x xs ih =>
    calc
      value (x::xs) = x+B*value xs := rfl
      _ = x+B*(F*value (rightRest F D xs)+hd0 xs%F) := by rw [ih]
      _ = (x%F+F*(x/F))+B*(F*value (rightRest F D xs)+hd0 xs%F) :=
        congrArg (fun z => z+B*(F*value (rightRest F D xs)+hd0 xs%F))
          (Nat.mod_add_div x F).symm
      _ = x%F+F*(x/F)+B*(F*value (rightRest F D xs))+B*(hd0 xs%F) := by
        rw [Nat.mul_add]; ac_rfl
      _ = F*(x/F+(hd0 xs%F)*D+B*value (rightRest F D xs))+x%F := by
        simp only [Nat.mul_add]
        rw [←he]; ac_rfl
      _ = F*value (rightRest F D (x::xs))+hd0 (x::xs)%F := rfl

theorem rightValue (F D : Nat) (xs : List Nat) (hf : 0<F) (he : F*D=B) :
    value (rightRest F D xs)=value xs/F :=
  ((euclid (value xs) F (value (rightRest F D xs)) (hd0 xs%F)
    hf (Nat.mod_lt _ hf) (rightValueSplit F D xs he)).1).symm

theorem rightWords (F D : Nat) (xs : List Nat)
    (hf : 0<F) (he : F*D=B) (hx : words xs) :
    words (rightRest F D xs) := by
  induction xs with
  | nil => exact True.intro
  | cons x xs ih =>
    have hq : x/F<D := by
      apply (Nat.div_lt_iff_lt_mul hf).2
      rw [Nat.mul_comm,he]
      exact hx.1
    have hb : x/F+(hd0 xs%F)*D<B := by
      calc
        x/F+(hd0 xs%F)*D < D+(hd0 xs%F)*D := Nat.add_lt_add_right hq _
        _ = ((hd0 xs%F)+1)*D := by rw [Nat.add_mul,Nat.one_mul,Nat.add_comm]
        _ ≤ F*D := Nat.mul_le_mul_right _ (Nat.succ_le_of_lt (Nat.mod_lt _ hf))
        _ = B := he
    exact ⟨hb,ih hx.2⟩

theorem rightAt (F D : Nat) (xs : List Nat) (k : Nat) :
    at0 (rightRest F D xs) k=at0 xs k/F+(at0 xs (k+1)%F)*D := by
  induction k generalizing xs with
  | zero => cases xs <;> simp [rightRest,at0,hd0]
  | succ k ih =>
    cases xs with
    | nil => simp [rightRest,at0]
    | cons x xs => exact ih xs

theorem rightAligned (D : Nat) (xs : List Nat) :
    rightRest 1 D xs=xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [rightRest,ih]

theorem dropWords (xs : List Nat) (k : Nat) (hx : words xs) : words (drop k xs) := by
  induction k generalizing xs with
  | zero => exact hx
  | succ k ih =>
    cases xs with
    | nil => exact ih [] True.intro
    | cons x xs => exact ih xs hx.2

theorem dropValue (xs : List Nat) (k : Nat) (hx : words xs) :
    value (drop k xs)=value xs/B^k := by
  have h := lowMod B k base_pos xs ((digits_word xs).2 hx)
  exact (by simpa only [eval_word] using h.2)

def rightShift (xs : List Nat) (d : Nat) : List Nat :=
  rightRest (limbFactor (d%32)) (limbComplement (d%32)) (drop (d/32) xs)

theorem rightShiftValue (xs : List Nat) (d : Nat) (hx : words xs) :
    value (rightShift xs d)=value xs/2^d := by
  have hf := factors (d%32) (Nat.le_of_lt (Nat.mod_lt _ (by decide)))
  have hd : 32*(d/32)+d%32=d := by rw [Nat.add_comm]; exact Nat.mod_add_div d 32
  unfold rightShift
  rw [rightValue _ _ _ hf.1 hf.2.2,dropValue _ _ hx,limbFactor,
      Nat.div_div_eq_div_mul,shiftFactor,hd]

theorem rightShiftWords (xs : List Nat) (d : Nat) (hx : words xs) :
    words (rightShift xs d) := by
  have hf := factors (d%32) (Nat.le_of_lt (Nat.mod_lt _ (by decide)))
  exact rightWords _ _ _ hf.1 hf.2.2 (dropWords _ _ hx)

/-- Trim only high zeroes. The representation of zero is one zero word. -/
def trimAux : List Nat → List Nat
  | [] => []
  | x::xs => match trimAux xs with
    | [] => if x=0 then [] else [x]
    | y::ys => x::y::ys
def trim (xs : List Nat) : List Nat :=
  match trimAux xs with
  | [] => [0]
  | x::ys => x::ys

theorem trimAuxValue (xs : List Nat) : value (trimAux xs)=value xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    cases ht : trimAux xs with
    | nil =>
      rw [ht] at ih
      simp only [value] at ih
      by_cases hz : x=0 <;> simp [trimAux,ht,hz,value,←ih]
    | cons y ys =>
      rw [ht] at ih
      simp only [trimAux,ht,value,←ih]

theorem trimValue (xs : List Nat) : value (trim xs)=value xs := by
  have h := trimAuxValue xs
  cases ht : trimAux xs with
  | nil => simpa [trim,ht,value] using (by simpa [ht,value] using h : 0=value xs)
  | cons x ys => simpa [trim,ht] using (by simpa [ht] using h : value (x::ys)=value xs)

theorem trimAuxWords (xs : List Nat) (hx : words xs) : words (trimAux xs) := by
  induction xs with
  | nil => exact True.intro
  | cons x xs ih =>
    have h := ih hx.2
    cases ht : trimAux xs with
    | nil =>
      by_cases hz : x=0
      · simp [trimAux,ht,hz,words]
      · simpa [trimAux,ht,hz,words] using hx.1
    | cons y ys =>
      rw [ht] at h
      exact (by simpa only [trimAux,ht,words] using (And.intro hx.1 h))

theorem trimWords (xs : List Nat) (hx : words xs) : words (trim xs) := by
  have h := trimAuxWords xs hx
  cases ht : trimAux xs with
  | nil => simpa [trim,ht,words] using base_pos
  | cons x xs => simpa [trim,ht] using (by simpa [ht] using h : words (x::xs))

def topPositive : List Nat → Prop
  | [] => False
  | [x] => 0<x
  | _::y::ys => topPositive (y::ys)

theorem trimAuxTop (xs : List Nat) (h : trimAux xs≠[]) :
    topPositive (trimAux xs) := by
  induction xs with
  | nil => exact (h rfl).elim
  | cons x xs ih =>
    cases ht : trimAux xs with
    | nil =>
      by_cases hz : x=0
      · exact (h (by simp [trimAux,ht,hz])).elim
      · simpa [trimAux,ht,hz,topPositive] using Nat.pos_of_ne_zero hz
    | cons y ys =>
      have hp := ih (by simp [ht])
      simpa [trimAux,ht,topPositive] using hp

theorem trimCanonical (xs : List Nat) : trim xs=[0] ∨ topPositive (trim xs) := by
  cases ht : trimAux xs with
  | nil => exact Or.inl (by simp [trim,ht])
  | cons x ys =>
    exact Or.inr (by simpa [trim,ht] using (trimAuxTop xs (by simp [ht])))

/-- For any safely measured c, a capped output still denotes the total value.
    Low padding and exact size are independent of trimming. -/
theorem measuredLow (xs : List Nat) (c : Nat) (hx : words xs)
    (hc : 0<c) (hv : value xs < B^cap c) :
    value (low (cap c) xs)=value xs ∧
    (low (cap c) xs).length=cap c ∧ words (low (cap c) xs) := by
  refine ⟨?_,lowLength _ _,?_⟩
  · have hh : eval B xs < B^cap c := by simpa only [eval_word] using hv
    simpa only [eval_word] using
      (lowFits B (cap c) base_pos xs ((digits_word _).2 hx) hh)
  · exact (digits_word _).1 (lowDigits B _ base_pos _ ((digits_word _).2 hx))

-- Selectors above the stored length and explicit padding agree.
theorem zeroAt (k j : Nat) : at0 (zeros k) j=0 := by
  induction k generalizing j with
  | zero => rfl
  | succ k ih => cases j with
    | zero => rfl
    | succ j => exact ih j

theorem padValue (xs : List Nat) (k : Nat) : value (xs++zeros k)=value xs := by
  rw [←eval_word,evalAppend,(zerosFacts B k base_pos).2.1,Nat.mul_zero,Nat.add_zero,eval_word]

theorem padAt (xs : List Nat) (k j : Nat) :
    at0 (xs++zeros k) j=at0 xs j := by
  induction xs generalizing j with
  | nil => exact zeroAt k j
  | cons x xs ih => cases j with
    | zero => rfl
    | succ j => exact ih j

theorem dropAt (xs : List Nat) (q j : Nat) :
    at0 (drop q xs) j=at0 xs (q+j) := by
  induction q generalizing xs with
  | zero => simp [drop]
  | succ q ih =>
    cases xs with
    | nil => simpa only [drop,tl0] using ih []
    | cons x xs =>
      rw [Nat.succ_add]
      exact ih xs

/-- Every binary column beyond 32 times the source length is zero. -/
theorem highBitZero (xs : List Nat) (hx : words xs) (k : Nat)
    (h : 32*xs.length≤k) : bit (value xs) k=0 := by
  have hj : xs.length≤k/32 := by
    apply (Nat.le_div_iff_mul_le (by decide : 0<32)).2
    rw [Nat.mul_comm]; exact h
  have hh := wordBit xs hx (k/32) (k%32) (Nat.mod_lt _ (by decide))
  rw [indexSplit,atOutside xs _ hj] at hh
  simpa [bit] using hh

/-- The simple maximum input *capacity* is a valid scan limit also for
    unequal lengths. A measured operand width can narrow AND further. -/
theorem commonHighZero (o : Op) (xs ys : List Nat) (hx : words xs) (hy : words ys)
    (k : Nat) (hk : max (32*xs.length) (32*ys.length)≤k) :
    boolOp o (bit (value xs) k) (bit (value ys) k)=0 := by
  rw [highBitZero xs hx _ (Nat.le_trans (Nat.le_max_left _ _) hk),
      highBitZero ys hy _ (Nat.le_trans (Nat.le_max_right _ _) hk)]
  exact boolZero o

theorem andNarrow (x y a b : Nat)
    (hx : ∀ i, a≤i → bit x i=0) (hy : ∀ i, b≤i → bit y i=0)
    (k : Nat) (hk : min a b≤k) : boolOp .band (bit x k) (bit y k)=0 := by
  by_cases hab : a≤b
  · rw [Nat.min_eq_left hab] at hk
    simp [boolOp,hx _ hk]
  · rw [Nat.min_eq_right (Nat.le_of_not_ge hab)] at hk
    simp [boolOp,hy _ hk]

-- A finite-set bridge, in which n is the universe {0,…,n−1}.
def setBits : Nat → (Nat→Nat) → List Nat
  | 0,_ => []
  | n+1,f => f 0 :: setBits n (fun i => f (i+1))
def encode (n : Nat) (f : Nat→Nat) := eval 2 (setBits n f)
def member (x i : Nat) : Prop := bit x i=1

theorem setBitsFacts (n : Nat) (f : Nat→Nat) (hf : ∀ i, f i<2) :
    (setBits n f).length=n ∧ digits 2 (setBits n f) := by
  induction n generalizing f with
  | zero => exact ⟨rfl,True.intro⟩
  | succ n ih =>
    obtain ⟨hl,hd⟩ := ih (fun i => f (i+1)) (fun i => hf _)
    exact ⟨by simp only [setBits,List.length_cons,hl],⟨hf 0,hd⟩⟩

theorem setBitsAt (n i : Nat) (f : Nat→Nat) (hi : i<n) :
    at0 (setBits n f) i=f i := by
  induction n generalizing i f with
  | zero => exact (Nat.not_lt_zero _ hi).elim
  | succ n ih =>
    cases i with
    | zero => rfl
    | succ i => exact ih i _ (Nat.lt_of_succ_lt_succ hi)

theorem encodeBound (n : Nat) (f : Nat→Nat) (hf : ∀ i, f i<2) :
    encode n f<2^n := by
  have h := evalBound 2 (by decide) _ (setBitsFacts n f hf).2
  rw [(setBitsFacts n f hf).1] at h
  exact h

theorem encodeBit (n i : Nat) (f : Nat→Nat) (hf : ∀ i, f i<2) (hi : i<n) :
    bit (encode n f) i=f i := by
  unfold encode bit
  rw [atEval 2 i (by decide) _ (setBitsFacts n f hf).2]
  exact setBitsAt n i f hi

theorem extAt (xs ys : List Nat) (hl : xs.length=ys.length)
    (h : ∀ i, i<xs.length → at0 xs i=at0 ys i) : xs=ys := by
  induction xs generalizing ys with
  | nil =>
    cases ys with
    | nil => rfl
    | cons y ys => simp at hl
  | cons x xs ih =>
    cases ys with
    | nil => simp at hl
    | cons y ys =>
      have hh : x=y := h 0 (Nat.zero_lt_succ _)
      have ht : xs.length=ys.length := Nat.succ.inj hl
      have he := ih ys ht (fun i hi => h (i+1) (Nat.succ_lt_succ hi))
      rw [hh,he]

/-- Encode then decode any word smaller than the universe's capacity.
    Conversely, encodeBit decodes every binary characteristic function. -/
theorem encodeReconstruct (n x : Nat) (hx : x<2^n) :
    encode n (bit x)=x := by
  have hf : ∀ i, bit x i<2 := bitBound x
  have hl := (setBitsFacts n (bit x) hf).1
  have he : setBits n (bit x)=unfoldDigits 2 n x := by
    apply extAt
    · rw [hl,unfoldLength]
    · intro i hi
      rw [hl] at hi
      rw [setBitsAt n i _ hi]
      exact (unfoldAt 2 n i x hi).symm
  rw [encode,he]
  exact unfoldFits 2 n x (by decide) hx

theorem boundedExtensionality (n x y : Nat) (hx : x<2^n) (hy : y<2^n)
    (h : ∀ i, i<n → (member x i ↔ member y i)) : x=y := by
  have he : setBits n (bit x)=setBits n (bit y) := by
    apply extAt
    · rw [(setBitsFacts n (bit x) (bitBound x)).1,
        (setBitsFacts n (bit y) (bitBound y)).1]
    · intro i hi
      rw [(setBitsFacts n (bit x) (bitBound x)).1] at hi
      rw [setBitsAt n i _ hi,setBitsAt n i _ hi]
      have hm := h i hi
      unfold member at hm
      rcases bitCases (bit x i) (bitBound x i) with hx'|hx' <;>
        rcases bitCases (bit y i) (bitBound y i) with hy'|hy' <;>
          simp_all
  calc
    x=encode n (bit x) := (encodeReconstruct n x hx).symm
    _=encode n (bit y) := congrArg (eval 2) he
    _=y := encodeReconstruct n y hy

def setCombine (o : Op) (n x y : Nat) : Nat := eval 2 (combineBits o n x y)

theorem setCombineBit (o : Op) (n i x y : Nat) (hi : i<n) :
    bit (setCombine o n x y) i=boolOp o (bit x i) (bit y i) := by
  unfold setCombine bit
  rw [atEval 2 i (by decide) _ (combineFacts o n x y).2]
  exact combineAt o n i x y hi

theorem intersection (n i x y : Nat) (hi : i<n) :
    member (setCombine .band n x y) i ↔ member x i ∧ member y i := by
  unfold member
  rw [setCombineBit .band n i x y hi]
  rcases bitCases _ (bitBound x i) with h|h <;>
    rcases bitCases _ (bitBound y i) with k|k <;> simp [boolOp,h,k]

theorem union (n i x y : Nat) (hi : i<n) :
    member (setCombine .bor n x y) i ↔ member x i ∨ member y i := by
  unfold member
  rw [setCombineBit .bor n i x y hi]
  rcases bitCases _ (bitBound x i) with h|h <;>
    rcases bitCases _ (bitBound y i) with k|k <;> simp [boolOp,h,k]

theorem symmdiff (n i x y : Nat) (hi : i<n) :
    member (setCombine .bxor n x y) i ↔
      (member x i ∧ ¬ member y i) ∨ (member y i ∧ ¬ member x i) := by
  unfold member
  rw [setCombineBit .bxor n i x y hi]
  rcases bitCases _ (bitBound x i) with h|h <;>
    rcases bitCases _ (bitBound y i) with k|k <;> simp [boolOp,h,k]

theorem differenceDigit (a b : Nat) (ha : a<2) (hb : b<2) :
    boolOp .bdiff a b = boolOp .bxor a (boolOp .band a b) := by
  rcases bitCases a ha with rfl|rfl <;>
    rcases bitCases b hb with rfl|rfl <;> decide

theorem difference (n i x y : Nat) (hi : i<n) :
    member (setCombine .bdiff n x y) i ↔ member x i ∧ ¬member y i := by
  unfold member
  rw [setCombineBit .bdiff n i x y hi]
  rcases bitCases _ (bitBound x i) with h|h <;>
    rcases bitCases _ (bitBound y i) with k|k <;> simp [boolOp,h,k]

-- Natural-number bounds for the C guard formulas. These cannot establish actual
-- object sizes, pointer arithmetic validity, host integer widths or a legal plan.
theorem prefixGuard (M v k : Nat) (hk : k≤M) :
    v≤(M-k)/2 ↔ 2*v+k≤M := by
  constructor
  · intro h
    have hm := (Nat.le_div_iff_mul_le (by decide : 0<2)).1 h
    rw [Nat.mul_comm] at hm
    calc
      2*v+k≤M-k+k := Nat.add_le_add_right hm _
      _=M := Nat.sub_add_cancel hk
  · intro h
    apply (Nat.le_div_iff_mul_le (by decide : 0<2)).2
    rw [Nat.mul_comm]
    have hh : 2*v+k≤(M-k)+k := by rw [Nat.sub_add_cancel hk]; exact h
    exact Nat.le_of_add_le_add_right hh

theorem noRecoveryAfterOverflow (M v k : Nat) (hv : M<v) :
    M<2*v+k := by
  calc
    M<v := hv
    _≤v+v := Nat.le_add_right _ _
    _≤2*v+k := by rw [Nat.succ_mul,Nat.one_mul]; exact Nat.le_add_right _ _

theorem capWithin (c M : Nat) (hc : 0<c) (h : c≤M) : cap c≤M := by
  calc
    cap c=(c-1)/32+1 := rfl
    _≤c-1+1 := Nat.add_le_add_right (Nat.div_le_self _ _) _
    _=c := Nat.sub_add_cancel hc
    _≤M := h

theorem allocationGuard (n s M : Nat) (hs : 0<s) (hc : n≤M/s) : n*s≤M :=
  (Nat.le_div_iff_mul_le hs).1 hc

theorem residualCounts (r : Nat) (hr : r<32) (hz : 0<r) :
    0<32-r ∧ 32-r<32 := by
  exact ⟨Nat.sub_pos_of_lt hr,Nat.sub_lt (by decide) hz⟩

/-- A source word shifted by r≤31 fits uint64_t.
    The sharper <2^63 result appears below as wideProduct63. -/
theorem wideProduct (x r : Nat) (hx : x<B) (hr : r<32) :
    x*limbFactor r<2^64 := by
  have hm : limbFactor r≤B := by
    have hf := factors r (Nat.le_of_lt hr)
    calc
      limbFactor r = limbFactor r*1 := by simp
      _ ≤ limbFactor r*limbComplement r := Nat.mul_le_mul_left _ hf.2.1
      _ = B := hf.2.2
  have hf := (factors r (Nat.le_of_lt hr)).1
  calc
    x*limbFactor r < B*limbFactor r := Nat.mul_lt_mul_of_pos_right hx hf
    _≤B*B := Nat.mul_le_mul_left _ hm
    _=2^64 := base_sq

theorem rightIndex (a q r j : Nat) (hc : 0<a- (32*q+r))
    (hj : j<cap (a-(32*q+r))) (hd : 32*q+r<a) :
    q+j<cap a := by
  let c := a-(32*q+r)
  have hq : j≤(c-1)/32 := Nat.le_of_lt_succ hj
  have hm : 32*j≤c-1 := by
    calc
      32*j≤32*((c-1)/32) := Nat.mul_le_mul_left _ hq
      _≤c-1 := by
        have he := Nat.mod_add_div (c-1) 32
        calc
          32*((c-1)/32)≤(c-1)%32+32*((c-1)/32) := Nat.le_add_left _ _
          _=c-1 := he
  have hsmall : 32*j<c := by
    calc
      32*j≤c-1 := hm
      _<c := by
        have he := Nat.sub_add_cancel hc
        calc
          c-1 < (c-1)+1 := Nat.lt_succ_self _
          _=c := he
  have he : c+(32*q+r)=a:=Nat.sub_add_cancel (Nat.le_of_lt hd)
  apply capacityIndex a (Nat.lt_of_le_of_lt (Nat.zero_le _) hd)
  calc
    32*(q+j)=32*q+32*j := Nat.mul_add _ _ _
    _<32*q+c := Nat.add_lt_add_left hsmall _
    _≤c+(32*q+r) := by rw [Nat.add_comm (32*q) c,Nat.add_assoc]; exact Nat.le_add_right _ _
    _=a := he

/-- Monotonicity through a factor, without a solver. -/
theorem powerMono (a b : Nat) (h : a≤b) : 2^a≤2^b := by
  calc
    2^a=2^a*1 := by simp
    _≤2^a*2^(b-a) := Nat.mul_le_mul_left _ (Nat.pow_pos (by decide))
    _=2^b := by rw [←Nat.pow_add,Nat.add_comm a (b-a),Nat.sub_add_cancel h]

theorem bitAbove (x a k : Nat) (h : x<2^a) (hk : a≤k) : bit x k=0 := by
  unfold bit
  rw [Nat.div_eq_of_lt (Nat.lt_of_lt_of_le h (powerMono a k hk))]
  decide

def exactWidth (x a : Nat) : Prop :=
  0<a ∧ x<2^a ∧ (x=0 ∧ a=1 ∨ 2^(a-1)≤x)

theorem widthAtTop (x a : Nat) (h : exactWidth x a) (hx : 0<x) : bit x (a-1)=1 := by
  have hlo : 2^(a-1)≤x := by
    rcases h.2.2 with hz|hl
    · exact (Nat.ne_of_gt hx hz.1).elim
    · exact hl
  have hp : 0<2^(a-1) := Nat.pow_pos (by decide)
  have he : a-1+1=a := Nat.sub_add_cancel h.1
  have hhi : x<2*2^(a-1) := by
    calc
      x<2^a := h.2.1
      _=2*2^(a-1) := by rw [←he,Nat.pow_succ,Nat.mul_comm]
  have hmul : 1*2^(a-1)≤x := by simpa only [Nat.one_mul] using hlo
  have hl := (Nat.le_div_iff_mul_le hp).2 hmul
  have hh := (Nat.div_lt_iff_lt_mul hp).2 hhi
  have eq : x/2^(a-1)=1 := Nat.le_antisymm (Nat.le_of_lt_succ hh) hl
  unfold bit
  rw [eq]
  decide

/-- Width shifts for positive input. Multiplying both width bounds by 2^d
    translates the top exponent by d. -/
theorem widthLeft (x a d : Nat) (h : exactWidth x a) (hx : 0<x) :
    exactWidth (x*2^d) (a+d) := by
  have hp : 0<2^d := Nat.pow_pos (by decide)
  have ha : 0<a+d := Nat.lt_of_lt_of_le h.1 (Nat.le_add_right _ _)
  refine ⟨ha,?_,Or.inr ?_⟩
  · rw [Nat.pow_add]
    exact Nat.mul_lt_mul_of_pos_right h.2.1 hp
  · have hlo : 2^(a-1)≤x := by
      rcases h.2.2 with hz|hl
      · exact (Nat.ne_of_gt hx hz.1).elim
      · exact hl
    have he : a+d-1=(a-1)+d := by
      calc
        a+d-1=((a-1)+1)+d-1 := by rw [Nat.sub_add_cancel h.1]
        _=(a-1)+d := by rw [Nat.add_right_comm,Nat.add_sub_cancel]
    rw [he,Nat.pow_add]
    exact Nat.mul_le_mul_right _ hlo

theorem overshift (x a d : Nat) (h : exactWidth x a) (hd : a≤d) :
    x/2^d=0 := Nat.div_eq_of_lt (Nat.lt_of_lt_of_le h.2.1 (powerMono a d hd))

theorem widthRight (x a d : Nat) (h : exactWidth x a) (hd : d<a) (hx : 0<x) :
    exactWidth (x/2^d) (a-d) := by
  have hlo : 2^(a-1)≤x := by
    rcases h.2.2 with hz|hl
    · exact (Nat.ne_of_gt hx hz.1).elim
    · exact hl
  have hp : 0<2^d := Nat.pow_pos (by decide)
  have hc : 0<a-d := Nat.sub_pos_of_lt hd
  have he : (a-d)+d=a := Nat.sub_add_cancel (Nat.le_of_lt hd)
  have he' : (a-d-1)+d=a-1 := by
    calc
      (a-d-1)+d=((a-d-1)+d+1)-1 := by rw [Nat.add_sub_cancel]
      _=(a-d+d)-1 := by rw [Nat.add_right_comm,Nat.sub_add_cancel hc]
      _=a-1 := by rw [he]
  refine ⟨hc,?_,Or.inr ?_⟩
  · apply (Nat.div_lt_iff_lt_mul hp).2
    rw [←Nat.pow_add,he]
    exact h.2.1
  · apply (Nat.le_div_iff_mul_le hp).2
    rw [←Nat.pow_add,he']
    exact hlo

theorem shiftZeroLeft (d : Nat) : 0*2^d=0 := Nat.zero_mul _
theorem shiftZeroRight (d : Nat) : 0/2^d=0 := Nat.zero_div _
theorem zeroWidth : exactWidth 0 1 := by decide

/-- Header-only overshift justification: d has width b, a has width h,
    and b>h. Then d≥2^(b−1)≥2^h>a. -/
theorem headerOvershift (d b a h : Nat) (had : exactWidth a h)
    (hdb : exactWidth d b) (hb : h<b) : a<d := by
  have hlo : 2^(b-1)≤d := by
    rcases hdb.2.2 with hz|hl
    · rw [hz.2] at hb
      exact (Nat.not_lt_of_ge had.1 hb).elim
    · exact hl
  have he : h≤b-1 := Nat.le_pred_of_lt hb
  exact Nat.lt_of_lt_of_le had.2.1 (Nat.le_trans (powerMono h (b-1) he) hlo)

theorem capAdequate (xs : List Nat) (c : Nat) (hx : words xs)
    (h : exactWidth (value xs) c) :
    value (low (cap c) xs)=value xs ∧
    (low (cap c) xs).length=cap c ∧ words (low (cap c) xs) := by
  apply measuredLow xs c hx h.1
  calc
    value xs<2^c := h.2.1
    _≤2^(32*cap c) := powerMono _ _ (capFacts c h.1).2.2
    _=B^cap c := by rw [base_eq,Nat.pow_mul]

/-- Finite-set operation fits its finite universe. -/
theorem setCombineBound (o : Op) (n x y : Nat) : setCombine o n x y<2^n := by
  have h := evalBound 2 (by decide) _ (combineFacts o n x y).2
  rw [(combineFacts o n x y).1] at h
  exact h

/-- A full emitted word array and the corresponding Boolean sum agree
    as naturals, not merely on queried bits. -/
theorem emittedValue (o : Op) (xs ys : List Nat) (n : Nat)
    (hx : words xs) (hy : words ys) :
    value (emitBin o n xs ys)=setCombine o (32*n) (value xs) (value ys) := by
  have hw := emitBinFacts o n xs ys
  have h := evalBound B base_pos _ ((digits_word _).2 hw.2)
  rw [eval_word,hw.1,base_eq,←Nat.pow_mul] at h
  apply boundedExtensionality (32*n) _ _ h (setCombineBound o _ _ _)
  intro i hi
  have hb := emitColumn o n (i/32) (i%32) xs ys hx hy
    (indexWord i n hi) (Nat.mod_lt _ (by decide))
  rw [indexSplit] at hb
  unfold member
  rw [hb,setCombineBit o (32*n) i _ _ hi]

/-- Separate the two disjoint binary blocks. This justifies OR as addition
    for both C residual shifts without importing a machine-word library. -/
theorem joinColumns (lo hi r n k : Nat) (hlo : lo<2^r) (hhi : hi<2^n) :
    bit (lo+2^r*hi) k = if k<r then bit lo k else bit hi (k-r) := by
  let ls := unfoldDigits 2 r lo
  let hs := unfoldDigits 2 n hi
  have hl := unfoldLength 2 r lo
  have hv : eval 2 (ls++hs)=lo+2^r*hi := by
    unfold ls hs
    rw [evalAppend,unfoldLength,unfoldFits 2 r lo (by decide) hlo,
        unfoldFits 2 n hi (by decide) hhi]
  have hd : digits 2 (ls++hs) := appendDigits 2 _ _
      (unfoldDigitsBound 2 r lo (by decide)) (unfoldDigitsBound 2 n hi (by decide))
  unfold bit
  rw [←hv,atEval 2 k (by decide) _ hd]
  by_cases hk : k<r
  · rw [if_pos hk,atAppendLeft]
    · exact unfoldAt 2 r k lo hk
    · simpa only [ls,unfoldLength] using hk
  · rw [if_neg hk]
    have he : ls.length+(k-r)=k := by
      rw [hl,Nat.add_comm,Nat.sub_add_cancel (Nat.le_of_not_gt hk)]
    calc
      at0 (ls++hs) k=at0 (ls++hs) (ls.length+(k-r)) :=
        congrArg (at0 (ls++hs)) he.symm
      _=at0 hs (k-r) := atAppendRight _ _ _
      _=(hi/2^(k-r))%2 := by
        rw [←atEval 2 (k-r) (by decide) hs
          (unfoldDigitsBound 2 n hi (by decide))]
        rw [unfoldFits 2 n hi (by decide) hhi]

/-- In the r=0 case the previous source contribution is zero because
    x<B. For residual r>0 the low and high fields are disjoint by joinColumns. -/
theorem leftLowDigit (F D x h : Nat) (he : F*D=B) (hd : 0<D) (hh : h<F) :
    (x*F+h)%B=(x%D)*F+h := by
  apply (euclid _ B (x/D) ((x%D)*F+h) base_pos (carryBound F D x h he hd hh) ?_).2
  rw [leftSplit F D x he]
  ac_rfl

theorem highBlock (F D x : Nat) (he : F*D=B) (hF : 0<F) (hD : 0<D) :
    (x*D)%B=(x%F)*D := by
  have hsmall : (x%F)*D<B := by
    rw [←he]
    exact Nat.mul_lt_mul_of_pos_right (Nat.mod_lt _ hF) hD
  apply (euclid _ B (x/F) ((x%F)*D) base_pos hsmall ?_).2
  calc
    x*D=(x%F+F*(x/F))*D := congrArg (fun t => t*D) (Nat.mod_add_div x F).symm
    _=B*(x/F)+(x%F)*D := by rw [Nat.add_mul,←he]; ac_rfl

theorem wideProduct63 (x r : Nat) (hx : x<B) (hr : r<32) :
    x*2^r<2^63 := by
  have hf : 0<2^r := Nat.pow_pos (by decide)
  have hm : r≤31 := Nat.le_of_lt_succ hr
  calc
    x*2^r<B*2^r := Nat.mul_lt_mul_of_pos_right hx hf
    _≤B*2^31 := Nat.mul_le_mul_left _ (powerMono r 31 hm)
    _=2^63 := by rw [base_eq,←Nat.pow_add]; decide

theorem leftOrSafe (lo carry r : Nat) (hlo : lo<B) (hr : r<32) (hc : carry<2^r) :
    lo*2^r+carry<2^64 := by
  have hcb : carry<B := Nat.lt_of_lt_of_le hc (by
    rw [base_eq]; exact powerMono r 32 (Nat.le_of_lt hr))
  calc
    lo*2^r+carry < 2^63+carry := Nat.add_lt_add_right (wideProduct63 lo r hlo hr) _
    _ < 2^63+B := Nat.add_lt_add_left hcb _
    _ ≤ 2^64 := by decide

theorem leftIndexZero (xs : List Nat) (d c j : Nat) (hj : j<cap c)
    (hq : j<d/32) : at0 (low (cap c) (leftShift xs d)) j=0 := by
  rw [lowAt _ _ _ hj]
  unfold leftShift
  have hh : j<(zeros (d/32)).length := by rw [(zerosFacts B _ base_pos).1]; exact hq
  rw [atAppendLeft _ _ _ hh]
  exact zeroAt _ _

/-- Per-destination C left coefficient (L96–99) when k>0.
    In the aligned case the carry is zero without executing a full-word shift. -/
theorem leftIndexCarry (xs : List Nat) (d c k : Nat)
    (hj : d/32+(k+1)<cap c) :
    at0 (low (cap c) (leftShift xs d)) (d/32+(k+1)) =
      (at0 xs (k+1)%limbComplement (d%32))*limbFactor (d%32)
        + at0 xs k/limbComplement (d%32) := by
  rw [lowAt _ _ _ hj]
  unfold leftShift
  calc
    at0 (zeros (d/32) ++ leftCarry (limbFactor (d%32))
      (limbComplement (d%32)) xs 0) (d/32+(k+1)) =
      at0 (zeros (d/32) ++ leftCarry (limbFactor (d%32))
        (limbComplement (d%32)) xs 0) ((zeros (d/32)).length+(k+1)) := by
      rw [(zerosFacts B (d/32) base_pos).1]
    _ = _ := by rw [atAppendRight]; exact leftAtTail _ _ _ _ _

theorem leftIndexFirst (xs : List Nat) (d c : Nat) (hj : d/32<cap c) :
    at0 (low (cap c) (leftShift xs d)) (d/32)=
      (at0 xs 0%limbComplement (d%32))*limbFactor (d%32) := by
  rw [lowAt _ _ _ hj]
  unfold leftShift
  have he : d/32=(zeros (d/32)).length+0 := by simp [(zerosFacts B _ base_pos).1]
  calc
    at0 (zeros (d/32) ++ leftCarry (limbFactor (d%32))
      (limbComplement (d%32)) xs 0) (d/32) =
      at0 (zeros (d/32) ++ leftCarry (limbFactor (d%32))
        (limbComplement (d%32)) xs 0) ((zeros (d/32)).length+0) :=
      congrArg (at0 _) he
    _ = _ := by rw [atAppendRight,leftAtHead,Nat.add_zero]

theorem rightIndexWord (xs : List Nat) (d c j : Nat) (hj : j<cap c) :
    at0 (low (cap c) (rightShift xs d)) j =
      at0 xs (d/32+j)/limbFactor (d%32)
      +(at0 xs (d/32+j+1)%limbFactor (d%32))*limbComplement (d%32) := by
  rw [lowAt _ _ _ hj]
  unfold rightShift
  rw [rightAt,dropAt,dropAt,Nat.add_assoc]

/-- Exact-width plans allocate exactly cap(c); scalar proof, not a C plan validator. -/
theorem leftPlan (xs : List Nat) (d a : Nat)
    (hx : words xs) (ha : exactWidth (value xs) a) (hz : 0<value xs) :
    value (low (cap (a+d)) (leftShift xs d))=value xs*2^d ∧
    (low (cap (a+d)) (leftShift xs d)).length=cap (a+d) := by
  have h : exactWidth (value (leftShift xs d)) (a+d) := by
    rw [leftShiftValue]; exact widthLeft _ _ _ ha hz
  have hh := capAdequate (leftShift xs d) _ (leftShiftWords xs d hx) h
  exact ⟨hh.1.trans (leftShiftValue xs d),hh.2.1⟩

theorem rightPlan (xs : List Nat) (d a : Nat)
    (hx : words xs) (ha : exactWidth (value xs) a) (hz : 0<value xs) (hd : d<a) :
    value (low (cap (a-d)) (rightShift xs d))=value xs/2^d ∧
    (low (cap (a-d)) (rightShift xs d)).length=cap (a-d) := by
  have h : exactWidth (value (rightShift xs d)) (a-d) := by
    rw [rightShiftValue xs d hx]; exact widthRight _ _ _ ha hd hz
  have hh := capAdequate (rightShift xs d) _ (rightShiftWords xs d hx) h
  exact ⟨hh.1.trans (rightShiftValue xs d hx),hh.2.1⟩

/-- The two block contributions have no jointly set bit. The Boolean OR
    column equals the numerical sum column, including beyond both blocks. -/
theorem orDisjointDigit (lo hi r n k : Nat) (hlo : lo<2^r) (hhi : hi<2^n) :
    boolOp .bor (bit (hi*2^r) k) (bit lo k) = bit (lo+2^r*hi) k := by
  have hz : 0<2^r := Nat.pow_pos (by decide)
  have hj := joinColumns lo hi r n k hlo hhi
  have hh := joinColumns 0 hi r n k hz hhi
  simp only [Nat.zero_add,Nat.mul_comm (2^r) hi] at hh
  rw [hh,hj]
  by_cases hk : k<r
  · simp [hk,bit,boolOp]
  · have hb := bitAbove lo r k hlo (Nat.le_of_not_gt hk)
    simp [hk,hb,boolOp]

theorem differenceValue (n x y : Nat) :
    setCombine .bdiff n x y =
      setCombine .bxor n x (setCombine .band n x y) := by
  apply boundedExtensionality n _ _ (setCombineBound _ _ _ _) (setCombineBound _ _ _ _)
  intro i hi
  unfold member
  rw [setCombineBit .bdiff n i x y hi,setCombineBit .bxor n i x _ hi,
      setCombineBit .band n i x y hi,differenceDigit _ _ (bitBound x i) (bitBound y i)]

/-- All bits at and above c being zero really bounds a known finite natural
    by 2^c, via its finite characteristic function (not merely by testing bits). -/
theorem boundFromZero (x c n : Nat) (hx : x<2^n)
    (hz : ∀ k, c≤k → bit x k=0) : x<2^c := by
  let y := encode c (bit x)
  have hy : y<2^c := encodeBound c _ (bitBound x)
  let m := max c n
  have hx' : x<2^m := Nat.lt_of_lt_of_le hx (powerMono n m (Nat.le_max_right _ _))
  have hy' : y<2^m := Nat.lt_of_lt_of_le hy (powerMono c m (Nat.le_max_left _ _))
  have he : x=y := by
    apply boundedExtensionality m x y hx' hy'
    intro i hi
    unfold member
    by_cases hc : i<c
    · rw [encodeBit c i _ (bitBound x) hc]
    · rw [hz i (Nat.le_of_not_gt hc),bitAbove y c i hy (Nat.le_of_not_gt hc)]
  rw [he]
  exact hy

/-- Top-down width measurement is exact for the actual returned natural,
    including the all-zero result and cancellation of high words. -/
theorem measuredExactWidth (o : Op) (xs ys : List Nat)
    (hx : words xs) (hy : words ys) (R : Nat)
    (hz : ∀ k, R≤k →
      boolOp o (bit (value xs) k) (bit (value ys) k)=0) :
    let f := fun k => boolOp o (bit (value xs) k) (bit (value ys) k)
    let c := scanWidth f R
    exactWidth (value (emitBin o (cap c) xs ys)) c := by
  let f := fun k => boolOp o (bit (value xs) k) (bit (value ys) k)
  let c := scanWidth f R
  let zs := emitBin o (cap c) xs ys
  have hc : 0<c := scanPositive f R
  have hb : value zs<2^(32*cap c) := by
    have hh := emitBinFacts o (cap c) xs ys
    have hv := evalBound B base_pos zs ((digits_word _).2 hh.2)
    rw [eval_word,hh.1,base_eq,←Nat.pow_mul] at hv
    exact hv
  have hf : ∀ k, bit (value zs) k=f k := measuredBin o xs ys hx hy R hz
  have hv : value zs<2^c := boundFromZero _ _ _ hb
    (fun k h => (hf k).trans (scanWidthZero f R hz k h))
  refine ⟨hc,hv,?_⟩
  by_cases h1 : c=1
  · by_cases h0 : value zs=0
    · exact Or.inl ⟨h0,h1⟩
    · right
      rw [h1]
      exact Nat.pos_of_ne_zero h0
  · right
    have hgt : 1<c := Nat.lt_of_le_of_ne hc (Ne.symm h1)
    by_cases htop : 2^(c-1)≤value zs
    · exact htop
    · have he : bit (value zs) (c-1)=0 :=
        bitAbove _ _ _ (Nat.lt_of_not_ge htop) (Nat.le_refl _)
      exact (scanTop f R hgt ((hf (c-1)).symm.trans he)).elim

/-- Max width is a sound scan start for zero-extended bitwise operands. -/
theorem wideResultZero (o : Op) (x y a b : Nat)
    (ha : exactWidth x a) (hb : exactWidth y b)
    (i : Nat) (hi : max a b≤i) :
    boolOp o (bit x i) (bit y i)=0 := by
  rw [bitAbove x a i ha.2.1 (Nat.le_trans (Nat.le_max_left _ _) hi),
      bitAbove y b i hb.2.1 (Nat.le_trans (Nat.le_max_right _ _) hi)]
  exact boolZero o

theorem equalWidthXorNarrow (x y a : Nat) (ha : exactWidth x a)
    (hb : exactWidth y a) (hx : 0<x) (hy : 0<y) (i : Nat) (hi : a-1≤i) :
    boolOp .bxor (bit x i) (bit y i)=0 := by
  by_cases h : a-1=i
  · rw [←h,widthAtTop x a ha hx,widthAtTop y a hb hy]
    decide
  · have hlt := Nat.lt_of_le_of_ne hi h
    have hge : a≤i := by
      rw [←Nat.sub_add_cancel ha.1]
      exact Nat.succ_le_of_lt hlt
    rw [bitAbove x a i ha.2.1 hge,bitAbove y a i hb.2.1 hge]
    exact boolZero _

-- Closed computations; these eight examples are proposed Lean reductions,
-- not observed elaboration or proof-kernel runs.
example : trim (leftShift [1] 32)=[0,1] := by decide
example : trim (leftShift [4294967295] 1)=[4294967294,1] := by decide
example : trim (rightShift [0,1] 32)=[1] := by decide
example : trim (rightShift [1] 33)=[0] := by decide
example : trim (emitBin .band 2 [0,1] [1])=[0] := by decide
example : trim (emitBin .bor 2 [0,1] [1])=[1,1] := by decide
example : trim (emitBin .bxor 1 [4294967295] [4294967295])=[0] := by decide
example : setCombine .bdiff 4 13 6=9 := by decide

end Dot0263
