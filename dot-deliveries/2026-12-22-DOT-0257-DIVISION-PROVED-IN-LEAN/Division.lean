import Lean
/-!
PROPOSED, uncompiled core-only draft. All arithmetic is mathematical Nat.
The C candidate is the hash-bound 0247 text; this file is not an installed
implementation. No admitted theorem or unproved local lemma. Every use of
division/modulo is for an explicit Euclidean split, estimate, or word update,
not a replacement of the long-division algorithm by Nat.div at the end.
-/
namespace Dot0257

def B : Nat := 4294967296
def half : Nat := 2147483648

def value : List Nat → Nat
  | [] => 0
  | d :: ds => d + B * value ds

def words : List Nat → Prop
  | [] => True
  | d :: ds => d < B ∧ words ds

-- Human reading: B is the positive numeral 4294967296. Closed natural comparison verifies positivity.
theorem Bpos : 0 < B := by decide
-- Human reading: half is the positive numeral 2147483648. Closed comparison verifies it.
theorem halfPos : 0 < half := by decide
-- Human reading: Adding 2147483648 to itself gives B. The equality is closed computation.
theorem halfDouble : half + half = B := by decide
-- Human reading: B=2^32 by numeral computation. Squaring gives 2^64.
theorem Bsq64 : B*B = 2^64 := by decide

/-- Natural right subtraction cancels addition under the indicated bound.
    It also gives x = y+(x-y), needed in the borrow identity. -/
-- Human reading: A subtraction with a known smaller operand is exact. Rearranging its standard cancellation identity gives the split.
theorem splitSub (x y : Nat) (h : y ≤ x) : x = y + (x-y) := by
  rw [Nat.add_comm y, Nat.sub_add_cancel h]

/-- Restrict a quotient by multiplying its denominator. This is the
    exact split supplied by core arithmetic, not machine-word division. -/
-- Human reading: The remainder is nonnegative. Euclidean decomposition bounds the multiple by x.
theorem floorLower (x k : Nat) : k*(x/k) ≤ x := by
  have he : x % k + k*(x/k) = x := Nat.mod_add_div x k
  calc
    k*(x/k) ≤ x%k+k*(x/k) := Nat.le_add_left _ _
    _ = x := he

-- Human reading: The remainder is strictly below k. Replacing it with k gives the next multiple and a strict upper bound.
theorem floorUpper (x k : Nat) (hk : 0 < k) :
    x < k*((x/k)+1) := by
  have he : x % k + k*(x/k) = x := Nat.mod_add_div x k
  have hm : x % k < k := Nat.mod_lt x hk
  calc
    x = x % k + k*(x/k) := he.symm
    _ < k + k*(x/k) := Nat.add_lt_add_right hm _
    _ = k*((x/k)+1) := by rw [Nat.mul_add, Nat.mul_one, Nat.add_comm]

/-- A representation as a multiple plus a bounded remainder pins both
    quotient and remainder. The lower and upper inequalities locate q. -/
-- Core signature uncertain: if le_div or div_lt names differ, derive by Nat.mod_add_div
-- and comparing consecutive positive multiples, exactly as the inequalities below.
-- Human reading: The given q locates x between adjacent multiples of d. Division inequalities pin q, and cancellation pins r.
theorem euclideanUnique (x d q r : Nat) (hd : 0 < d)
    (hr : r < d) (he : x = d*q+r) :
    q = x/d ∧ r = x%d := by
  have hl : q*d ≤ x := by
    rw [he, Nat.mul_comm q d]
    exact Nat.le_add_right _ _
  have hu : x < (q+1)*d := by
    rw [he, Nat.add_mul, Nat.one_mul, Nat.mul_comm q d]
    exact Nat.add_lt_add_left hr _
  have hq1 : q ≤ x/d := (Nat.le_div_iff_mul_le hd).2 hl
  have hq2 : x/d < q+1 := (Nat.div_lt_iff_lt_mul hd).2 hu
  have hq : q = x/d := Nat.le_antisymm hq1 (Nat.le_of_lt_succ hq2)
  have hm : x%d + d*(x/d) = x := Nat.mod_add_div x d
  rw [← hq] at hm
  have hr' : d*q+r = d*q+x%d := by
    calc
      d*q+r = x := he.symm
      _ = x%d+d*q := hm.symm
      _ = d*q+x%d := Nat.add_comm _ _
  exact ⟨hq, Nat.add_left_cancel hr'⟩

/-- Two bounded Euclidean decompositions coincide, by locating each
    integer quotient between the same consecutive multiples. -/
-- Human reading: Each candidate decomposes x with a remainder below d. Both therefore have the same quotient and remainder.
theorem twoEuclidean (x d q r q' r' : Nat) (hd : 0 < d)
    (hr : r < d) (hr' : r' < d)
    (he : x = d*q+r) (he' : x = d*q'+r') :
    q=q' ∧ r=r' := by
  obtain ⟨hq,hrr⟩ := euclideanUnique x d q r hd hr he
  obtain ⟨hq',hrr'⟩ := euclideanUnique x d q' r' hd hr' he'
  exact ⟨hq.trans hq'.symm,hrr.trans hrr'.symm⟩

/-- Taking the high part of W = qD+r cannot cause its quotient estimate
    to be too small. The lower multiple of the high part of D is ≤ D,
    while its next multiple is strictly greater. -/
-- Human reading: The lower multiple of D/k fits W; the next multiple of D/k is greater than D. Multiplying each by q or q+1 gives both inequalities after division by k.
theorem prefixSandwich (W D q r k : Nat) (hk : 0 < k)
    (hr : r < D) (hw : W = D*q+r) :
    q*(D/k) ≤ W/k ∧ W/k < (q+1)*(D/k+1) := by
  have h1 : (q*(D/k))*k ≤ W := by
    calc
      (q*(D/k))*k = q*(k*(D/k)) := by ac_rfl
      _ ≤ q*D := Nat.mul_le_mul_left q (floorLower D k)
      _ ≤ W := by rw [hw, Nat.mul_comm q D]; exact Nat.le_add_right _ _
  have h2 : W < ((q+1)*(D/k+1))*k := by
    calc
      W = D*q+r := hw
      _ < D*q+D := Nat.add_lt_add_left hr _
      _ = (q+1)*D := by rw [Nat.add_mul, Nat.one_mul, Nat.mul_comm q D]
      _ ≤ (q+1)*(k*((D/k)+1)) := Nat.mul_le_mul_left _ (Nat.le_of_lt (floorUpper D k hk))
      _ = ((q+1)*(D/k+1))*k := by ac_rfl
  exact ⟨(Nat.le_div_iff_mul_le hk).2 h1,
    (Nat.div_lt_iff_lt_mul hk).2 h2⟩

def estimate (d h : Nat) : Nat := min (B-1) (h/d)

/-- The high-word estimate is never too small and no more than two too
    large. The only inequality needing normalization is q+1 ≤ 2d. -/
-- Human reading: q+1≤B≤2d bounds the possible extra term in the prefix quotient by 2d. Clipping at B−1 retains q and the upper bound.
theorem estimateBounds (q d h : Nat) (hq : q < B)
    (hd : half ≤ d) (hl : q*d ≤ h)
    (hu : h < (q+1)*(d+1)) :
    q ≤ estimate d h ∧ estimate d h ≤ q+2 := by
  have hd0 : 0 < d := Nat.lt_of_lt_of_le halfPos hd
  have hq1 : q+1 ≤ B := Nat.succ_le_of_lt hq
  have hq2 : q+1 ≤ d+d := by
    calc
      q+1 ≤ B := hq1
      _ = half+half := halfDouble.symm
      _ ≤ d+d := Nat.add_le_add hd hd
  have h3 : h < (q+3)*d := by
    apply Nat.lt_of_lt_of_le hu
    calc
      (q+1)*(d+1) = (q+1)*d+(q+1) := by rw [Nat.mul_add,Nat.mul_one]
      _ ≤ (q+1)*d+(d+d) := Nat.add_le_add_left hq2 _
      _ = (q+3)*d := by
        rw [show q+3 = (q+1)+1+1 by ac_rfl,
          Nat.add_mul, Nat.add_mul, Nat.one_mul]
        ac_rfl
  have h4 : h/d ≤ q+2 :=
    Nat.le_of_lt_succ ((Nat.div_lt_iff_lt_mul hd0).2 h3)
  unfold estimate
  constructor
  · exact Nat.le_min (Nat.le_sub_of_add_le hq1)
      ((Nat.le_div_iff_mul_le hd0).2 hl)
  · exact Nat.le_trans (Nat.min_le_right _ _) h4

/-- The next-word test retains q and rejects everything ≥q+2. The
    upper prefix sandwich follows from q+1≤T by distributing multiplication. -/
-- Human reading: Use the same high-part sandwich with the two-word divisor prefix. Now q+1≤T, so the upper endpoint is (q+2)T.
theorem nextPrefix (W D q r k : Nat) (hk : 0 < k)
    (hr : r < D) (hw : W=D*q+r) (hqT : q+1 ≤ D/k) :
    q*(D/k) ≤ W/k ∧ W/k < (q+2)*(D/k) := by
  obtain ⟨hl,hu⟩ := prefixSandwich W D q r k hk hr hw
  refine ⟨hl,Nat.lt_of_lt_of_le hu ?_⟩
  calc
    (q+1)*(D/k+1) = (q+1)*(D/k)+(q+1) := by rw [Nat.mul_add,Nat.mul_one]
    _ ≤ (q+1)*(D/k)+D/k := Nat.add_le_add_left hqT _
    _ = (q+2)*(D/k) := by
      rw [show q+2 = (q+1)+1 by rfl,Nat.add_mul,Nat.one_mul]

def decIf (T A a : Nat) : Nat := if A < a*T then a-1 else a
def revise (T A a : Nat) : Nat := decIf T A (decIf T A a)

/-- A single test cannot reduce below q, since a rejected candidate is
    strictly greater than q. The new candidate is also at most its old value. -/
-- Human reading: A rejected a is strictly greater than q, since qT≤A. Decrementing it cannot go below q or above itself.
theorem decKeeps (T A a q : Nat) (hl : q*T ≤ A) (ha : q≤a) :
    q ≤ decIf T A a ∧ decIf T A a ≤ a := by
  unfold decIf
  split
  next h =>
    have hqa : q < a := by
      by_contra hn
      have hle : a ≤ q := Nat.le_of_not_gt hn
      have ht : a*T ≤ q*T := Nat.mul_le_mul_right T hle
      exact (Nat.not_lt_of_ge (Nat.le_trans ht hl)) h
    exact ⟨Nat.le_sub_of_add_le (Nat.succ_le_of_lt hqa), Nat.sub_le _ _⟩
  next _ => exact ⟨ha,Nat.le_refl _⟩

/-- After at most two tests, candidate a lies between q and q+1 and
    passes the prefix comparison. If the first test rejects, a drops
    by one. If it does not reject, the second is an exact no-op. -/
-- Human reading: A candidate at q+2 fails the first prefix test. After the first test the candidate is at most q+1, so a second rejection drops it to q; if it passes it remains unchanged.
theorem twoTests (T A a q : Nat) (hl : q*T≤A)
    (hu : A<(q+2)*T) (ha : q≤a) (hb : a≤q+2) :
    q≤revise T A a ∧ revise T A a≤q+1 ∧ revise T A a*T≤A := by
  have keep := decKeeps T A a q hl ha
  have keep2 := decKeeps T A (decIf T A a) q hl keep.1
  have first_bound : decIf T A a ≤ q+1 := by
    unfold decIf
    split
    next _ =>
      exact (Nat.sub_le_iff_le_add).2 (by
        simpa only [show q+1+1=q+2 by rfl] using hb)
    next hn =>
      have hpass : a*T≤A := Nat.le_of_not_gt hn
      by_contra hbad
      have hge : q+2≤a := Nat.succ_le_of_lt (Nat.lt_of_not_ge hbad)
      have hn2 : (q+2)*T≤A := Nat.le_trans (Nat.mul_le_mul_right T hge) hpass
      exact (Nat.not_lt_of_ge hn2) hu
  unfold revise
  refine ⟨keep2.1,Nat.le_trans keep2.2 first_bound,?_⟩
  -- Alternative elaboration: unfold only the outer decIf with simp [decIf,h].
  by_cases h : A < decIf T A a*T
  · have hqa : q<decIf T A a := by
      by_contra hn
      exact (Nat.not_lt_of_ge
        (Nat.le_trans (Nat.mul_le_mul_right T (Nat.le_of_not_gt hn)) hl)) h
    have heq : decIf T A a=q+1 :=
      Nat.le_antisymm first_bound (Nat.succ_le_of_lt hqa)
    rw [decIf,if_pos h,heq,Nat.add_sub_cancel]
    exact hl
  · rw [decIf,if_neg h]
    exact Nat.le_of_not_gt h

/-- The high prefix splits into two successive base digits.  Prove this
    without a guessed div-div rewrite, by uniqueness of Euclidean division
    for x with denominator k*B. -/
-- Human reading: Use two nested Euclidean splits by k then B. Their combined remainder is <Bk, so uniqueness gives the upper prefix identity.
theorem prefixTwo (x k : Nat) (hk : 0<k) :
    x/k = B*(x/(B*k)) + (x/k)%B := by
  let z := x%k
  let e := (x/k)%B
  let d := (x/k)/B
  have hz : z<k := Nat.mod_lt _ hk
  have he : e<B := Nat.mod_lt _ Bpos
  have hrest : z+k*e < B*k := by
    calc
      z+k*e < k+k*e := Nat.add_lt_add_right hz _
      _ = k*(e+1) := by rw [Nat.mul_add,Nat.mul_one,Nat.add_comm]
      _ ≤ k*B := Nat.mul_le_mul_left k (Nat.succ_le_of_lt he)
      _ = B*k := Nat.mul_comm _ _
  have hx : x = (B*k)*d+(z+k*e) := by
    calc
      x = z+k*(x/k) := (Nat.mod_add_div x k).symm
      _ = z+k*(e+B*d) := by rw [show e+B*d = x/k from Nat.mod_add_div (x/k) B]
      _ = (B*k)*d+(z+k*e) := by rw [Nat.mul_add]; ac_rfl
  obtain ⟨hd,_⟩ := euclideanUnique x (B*k) d (z+k*e)
      (Nat.mul_pos Bpos hk) hrest hx
  calc
    x/k = e+B*d := (Nat.mod_add_div (x/k) B).symm
    _ = B*(x/(B*k))+e := by rw [hd,Nat.add_comm]

/-- Once a prefix candidate passes, subtract its multiple. If it is
    too high, it equals q+1; one add-back restores the Euclidean residue.
    This value-level algorithm represents signed subtraction without Int:
    the negative magnitude is aD-W. -/
def correctValue (D W a : Nat) : Nat × Nat :=
  if a*D≤W then (a,W-a*D) else (a-1,D-(a*D-W))

-- Human reading: If aD≤W, then a=q. Otherwise a=q+1 and aD−W=D−r; subtracting this magnitude from D recovers r.
theorem correctValue_eq (D W q r a : Nat) (hr : r<D)
    (hw : W=D*q+r) (hl : q≤a) (hu : a≤q+1) :
    correctValue D W a=(q,r) := by
  have hD : 0<D := Nat.lt_of_le_of_lt (Nat.zero_le r) hr
  by_cases h : a*D≤W
  · have haq : a≤q := by
      by_contra hn
      have hs : q+1≤a := Nat.succ_le_of_lt (Nat.lt_of_not_ge hn)
      have hh : (q+1)*D≤W := Nat.le_trans (Nat.mul_le_mul_right D hs) h
      have hlt : W<(q+1)*D := by
        rw [hw,Nat.add_mul,Nat.one_mul,Nat.mul_comm q D]
        exact Nat.add_lt_add_left hr _
      exact (Nat.not_lt_of_ge hh) hlt
    have ha : a=q := Nat.le_antisymm haq hl
    have hres : W-a*D=r := by
      calc
        W-a*D = (D*q+r)-q*D := by rw [hw,ha]
        _ = r := by rw [Nat.mul_comm D q,Nat.add_comm (q*D) r,Nat.add_sub_cancel]
    unfold correctValue
    rw [if_pos h,hres,ha]
  · have haq : q<a := by
      by_contra hn
      have hh : a*D≤q*D := Nat.mul_le_mul_right D (Nat.le_of_not_gt hn)
      have hh' : q*D≤W := by rw [hw,Nat.mul_comm q D]; exact Nat.le_add_right _ _
      exact h (Nat.le_trans hh hh')
    have ha : a=q+1 := Nat.le_antisymm hu (Nat.succ_le_of_lt haq)
    have hdiff : a*D-W = D-r := by
      rw [ha,hw,Nat.add_mul,Nat.one_mul,Nat.mul_comm q D,Nat.add_sub_add_left]
    have hrle := Nat.le_of_lt hr
    have hback : D-(D-r)=r := by
      calc
        D-(D-r) = (r+(D-r))-(D-r) :=
          congrArg (fun z => z-(D-r)) (splitSub D r hrle)
        _ = r := Nat.add_sub_cancel _ _
    rw [correctValue,if_neg h,hdiff,ha,Nat.add_sub_cancel,hback]

/-- The normalized divisor and window, expressed via k=B^(N−2).
    W<BD implies the true digit q<B. d≥half, T≥B follow from the
    lower normalized bound D≥half*(B*k). -/
def correctedDigit (D W k : Nat) : Nat :=
  revise (D/k) (W/k) (estimate (D/(B*k)) (W/(B*k)))

def normalizedStep (D W k : Nat) : Nat × Nat :=
  correctValue D W (correctedDigit D W k)

-- Human reading: Normalization gives d≥half and T≥B. Apply the two estimate lemmas and the one-add-back theorem to the true Euclidean split.
theorem normalizedStep_eq (D W k : Nat) (hk : 0<k)
    (hn : half*(B*k)≤D) (hw : W<B*D)
    (hd : 0<D) : normalizedStep D W k=(W/D,W%D) := by
  let q := W/D
  let r := W%D
  have hr : r<D := Nat.mod_lt _ hd
  have he : W=D*q+r := by
    rw [Nat.add_comm]; exact (Nat.mod_add_div W D).symm
  have hq : q<B := (Nat.div_lt_iff_lt_mul hd).2 hw
  have hBk := Nat.mul_pos Bpos hk
  have htop : half≤D/(B*k) := (Nat.le_div_iff_mul_le hBk).2 hn
  obtain ⟨hl,hu⟩ := prefixSandwich W D q r (B*k) hBk hr he
  obtain ⟨ha,hb⟩ := estimateBounds q (D/(B*k)) (W/(B*k)) hq htop hl hu
  have hT : B≤D/k := by
    apply (Nat.le_div_iff_mul_le hk).2
    calc
      B*k = 1*(B*k) := by rw [Nat.one_mul]
      _ ≤ half*(B*k) := Nat.mul_le_mul_right _ (by decide : 1≤half)
      _ ≤ D := hn
  have hqT : q+1≤D/k := Nat.le_trans (Nat.succ_le_of_lt hq) hT
  obtain ⟨htlo,hthi⟩ := nextPrefix W D q r k hk hr he hqT
  obtain ⟨hc,hc',_⟩ := twoTests (D/k) (W/k) _ q htlo hthi ha hb
  exact correctValue_eq D W q r _ hr he hc hc'

/-- Every fixed-length encoding is little-endian; the width is explicit
    so a padded high zero remains observable for the arithmetic window. -/
def digitsFixed : Nat → Nat → List Nat
  | 0, _ => []
  | n+1,x => (x%B)::digitsFixed n (x/B)

-- Human reading: Every recursive clause emits one word. Induction on requested count fixes the length.
theorem fixed_length (n x : Nat) : (digitsFixed n x).length=n := by
  induction n generalizing x with
  | zero => rfl
  | succ n ih => simp only [digitsFixed,List.length_cons,ih]

-- Human reading: Each low word is a remainder modulo B. Induction proves all emitted words are bounded.
theorem fixed_words (n x : Nat) : words (digitsFixed n x) := by
  induction n generalizing x with
  | zero => exact True.intro
  | succ n ih => exact ⟨Nat.mod_lt x Bpos,ih (x/B)⟩

/-- This is existence of an exact fixed-limb encoding. The quotient
    by the first word base fits the remaining positions by the same bound. -/
-- Human reading: The quotient after removing one low word fits the remaining positions. Inductive reconstruction and remainder-plus-quotient reconstruct x.
theorem fixed_value (n x : Nat) (h : x<B^n) :
    value (digitsFixed n x)=x := by
  induction n generalizing x with
  | zero =>
    have hx : x=0 := Nat.eq_zero_of_le_zero (Nat.le_of_lt_succ (by
      simpa only [Nat.pow_zero] using h))
    rw [hx]; rfl
  | succ n ih =>
    have hq : x/B < B^n := (Nat.div_lt_iff_lt_mul Bpos).2 (by
      simpa only [Nat.pow_succ] using h)
    change x%B+B*value (digitsFixed n (x/B))=x
    rw [ih (x/B) hq]
    exact Nat.mod_add_div x B

/-- A bounded list fits its positional capacity.  The proof combines the
    low word < B with the inductive high part < B^n. -/
-- Human reading: The low word is less than B and the high part less than its capacity. Multiplying the high bound by B gives the next positional capacity.
theorem value_lt_capacity (xs : List Nat) (h : words xs) :
    value xs < B^xs.length := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    have hx := h.1
    have ht := ih h.2
    have hs : value xs+1 ≤ B^xs.length := Nat.succ_le_of_lt ht
    calc
      value (x::xs) = x+B*value xs := rfl
      _ < B+B*value xs := Nat.add_lt_add_right hx _
      _ = B*(value xs+1) := by rw [Nat.mul_add,Nat.mul_one,Nat.add_comm]
      _ ≤ B*(B^xs.length) := Nat.mul_le_mul_left B hs
      _ = B^(x::xs).length := by rw [List.length_cons,Nat.pow_succ,Nat.mul_comm]

/-- The product carry and emitted low word satisfy the exact splitting
    equation for the C multiply-subtract loop. -/
def prodSum (a d c : Nat) := a*d+c
def lowProd (a d c : Nat) := prodSum a d c % B
def highProd (a d c : Nat) := prodSum a d c / B

-- Human reading: The product and carry are a Euclidean split by B. The low plus B times high is exactly the input product sum.
theorem productSplit (a d c : Nat) :
    lowProd a d c+B*highProd a d c=a*d+c :=
  Nat.mod_add_div (prodSum a d c) B

-- Human reading: Each operand is at most B−1. The maximum sum (B−1)^2+B−1 is below B².
theorem product64 (a d c : Nat) (ha : a<B) (hd : d<B) (hc : c<B) :
    prodSum a d c < B*B := by
  change a<4294967295+1 at ha
  change d<4294967295+1 at hd
  change c<4294967295+1 at hc
  have h1 := Nat.mul_le_mul (Nat.le_of_lt_succ ha) (Nat.le_of_lt_succ hd)
  have h2 := Nat.add_le_add h1 (Nat.le_of_lt_succ hc)
  exact Nat.lt_of_le_of_lt h2 (by decide :
      4294967295*4294967295+4294967295<B*B)

-- Human reading: The low part is a remainder; the previous bound makes its quotient less than B. Both fit words.
theorem productWords (a d c : Nat) (ha : a<B) (hd : d<B) (hc : c<B) :
    lowProd a d c<B ∧ highProd a d c<B :=
  ⟨Nat.mod_lt _ Bpos,(Nat.div_lt_iff_lt_mul Bpos).2 (product64 a d c ha hd hc)⟩

/-- C subtracts a low product word plus incoming borrow; choosing
    borrow=1 supplies B before subtraction, not signed arithmetic. -/
def subDigit (old sub : Nat) : Nat × Nat :=
  if old<sub then (old+B-sub,1) else (old-sub,0)

-- Human reading: If old<sub add B before subtract and set borrow one. Otherwise subtract directly; the exact relation old+B borrow=out+sub follows, with out<B.
theorem subDigit_ok (old sub : Nat) (ho : old<B) (hs : sub≤B) :
    (subDigit old sub).1<B ∧ (subDigit old sub).2≤1 ∧
    old+B*(subDigit old sub).2=(subDigit old sub).1+sub := by
  unfold subDigit
  split
  next hb =>
    have hle : sub≤old+B := Nat.le_trans hs (Nat.le_add_left _ _)
    have hgt : old+B<sub+B := Nat.add_lt_add_right hb _
    refine ⟨?_,by decide,?_⟩
    · exact (Nat.sub_lt_iff_lt_add hle).2 (by simpa only [Nat.add_comm] using hgt)
    · simp only [Nat.mul_one]
      exact (Nat.sub_add_cancel hle).symm
  next hb =>
    have hle : sub≤old := Nat.le_of_not_gt hb
    refine ⟨Nat.lt_of_le_of_lt (Nat.sub_le _ _) ho,by decide,?_⟩
    simp only [Nat.mul_zero,Nat.add_zero]
    exact (Nat.sub_add_cancel hle).symm

/-- Descend the N product words and one top subtraction. The returned
    flag is the borrow beyond the whole N+1-word window. -/
def mulSub (a : Nat) : List Nat → List Nat → Nat → Nat → List Nat × Nat
  | [], old::_, c, b =>
    let p := subDigit old (c+b)
    ([p.1],p.2)
  | [], [], _, _ => ([],0)
  | d::ds, old::us, c, b =>
    let p := subDigit old (lowProd a d c+b)
    let t := mulSub a ds us (highProd a d c) p.2
    (p.1::t.1,t.2)
  | _::_, [], _, _ => ([],0)

/-- One word subtraction followed by the unchanged recursive suffix
    obeys exact unsigned wrap arithmetic. The identity proves the top
    borrow flag is not a heuristic sign test. -/
-- Alternative elaboration: prove the displayed equality with an explicit
-- auxiliary additive rearrangement, then apply Nat.add_right_cancel to B*p.2.
-- Human reading: Multiply the recursive high equality by B and add the first word identity. Recombine the product split and cancel the two occurrences of the outgoing low borrow.
theorem mulSub_ok (a : Nat) (ds us : List Nat) (c b : Nat)
    (ha : a<B) (hd : words ds) (hu : words us)
    (hc : c<B) (hb : b≤1) (hlen : us.length=ds.length+1) :
    words (mulSub a ds us c b).1 ∧
    (mulSub a ds us c b).1.length=us.length ∧
    (mulSub a ds us c b).2≤1 ∧
    value us+(mulSub a ds us c b).2*B^us.length
      = value (mulSub a ds us c b).1+a*value ds+c+b := by
  induction ds generalizing us c b with
  | nil =>
    cases us with
    | nil => simp at hlen
    | cons old us =>
      cases us with
      | nil =>
        have hs : c+b≤B := Nat.le_trans (Nat.add_le_add (Nat.le_of_lt_succ hc) hb) (by decide)
        obtain ⟨hw,hbr,he⟩ := subDigit_ok old (c+b) hu.1 hs
        change words [ (subDigit old (c+b)).1 ] ∧
          [ (subDigit old (c+b)).1 ].length = [old].length ∧
          (subDigit old (c+b)).2≤1 ∧
          value [old]+(subDigit old (c+b)).2*B^[old].length=
          value [(subDigit old (c+b)).1]+a*value []+c+b
        refine ⟨⟨hw,True.intro⟩,rfl,hbr,?_⟩
        simp only [value,List.length_cons,List.length_nil,Nat.pow_one,Nat.mul_zero,Nat.add_zero]
        rw [Nat.mul_comm (subDigit old (c+b)).2 B,he]
        ac_rfl
      | cons old' us => simp at hlen
  | cons d ds ih =>
    cases us with
    | nil => simp at hlen
    | cons old us =>
      have hlen' : us.length=ds.length+1 := Nat.succ.inj (by
        simpa only [List.length_cons] using hlen)
      obtain ⟨hlow,hhigh⟩ := productWords a d c ha hd.1 hc
      have hs : lowProd a d c+b≤B :=
        Nat.le_trans (Nat.add_le_add (Nat.le_of_lt_succ hlow) hb) (by decide)
      let p := subDigit old (lowProd a d c+b)
      obtain ⟨hp,hpb,he⟩ := subDigit_ok old (lowProd a d c+b) hu.1 hs
      let t := mulSub a ds us (highProd a d c) p.2
      obtain ⟨ht,htlen,htb,hte⟩ := ih us (highProd a d c) p.2 hd.2 hu.2 hhigh hpb hlen'
      change words (p.1::t.1) ∧ (p.1::t.1).length=(old::us).length ∧ t.2≤1 ∧
        value (old::us)+t.2*B^(old::us).length=value (p.1::t.1)+a*value (d::ds)+c+b
      refine ⟨⟨hp,ht⟩,congrArg Nat.succ htlen,htb,?_⟩
      -- Add the outgoing low borrow to each side, substitute the two
      -- equations, and cancel it. All rearrangements are distributivity.
      have hcanc : (value (old::us)+t.2*B^(old::us).length)+B*p.2 =
          (value (p.1::t.1)+a*value (d::ds)+c+b)+B*p.2 := by
        calc
          (value (old::us)+t.2*B^(old::us).length)+B*p.2
            = (old+B*p.2)+B*(value us+t.2*B^us.length) := by
                simp only [value,List.length_cons,Nat.pow_succ,Nat.mul_add]
                ac_rfl
          _ = (p.1+(lowProd a d c+b))+B*(value us+t.2*B^us.length) := by rw [he]
          _ = (p.1+(lowProd a d c+b))+B*(value t.1+a*value ds+highProd a d c+p.2) := by rw [hte]
          _ = (value (p.1::t.1)+a*value (d::ds)+c+b)+B*p.2 := by
                simp only [value,Nat.mul_add]
                -- The core product equation is the only non-associative rewrite.
                have hprod := productSplit a d c
                calc
                  p.1+(lowProd a d c+b)+(B*(value t.1)+B*(a*value ds)+B*highProd a d c+B*p.2)
                    = (lowProd a d c+B*highProd a d c)+p.1+b+B*value t.1+B*(a*value ds)+B*p.2 := by ac_rfl
                  _ = (a*d+c)+p.1+b+B*value t.1+B*(a*value ds)+B*p.2 := by rw [hprod]
                  _ = p.1+B*value t.1+(a*d+a*(B*value ds))+c+b+B*p.2 := by ac_rfl
      exact Nat.add_right_cancel hcanc

/-- Add a divisor padded by one zero word into a fixed window. The
    returned carry is that beyond the last word and is intentionally dropped
    in C after add-back. -/
def addWindow : List Nat → List Nat → Nat → List Nat × Nat
  | [], [], c => ([],c)
  | x::xs, d::ds, c =>
    let s := x+d+c
    let t := addWindow xs ds (s/B)
    (s%B::t.1,t.2)
  | _, _, _ => ([],0)

-- Human reading: The worst sum is 2(B−1)+1. This is strictly below 2B.
theorem addSumBound (x d c : Nat) (hx : x<B) (hd : d<B) (hc : c≤1) :
    x+d+c<2*B := by
  change x<4294967295+1 at hx
  change d<4294967295+1 at hd
  exact Nat.lt_of_le_of_lt (Nat.add_le_add (Nat.add_le_add
    (Nat.le_of_lt_succ hx) (Nat.le_of_lt_succ hd)) hc) (by decide)

-- Human reading: The first output word is a remainder of x+d+c, and the next carry is its quotient. Expand the inductive identity by B and substitute the split.
theorem addWindow_ok (xs ds : List Nat) (c : Nat)
    (hx : words xs) (hd : words ds) (hc : c≤1)
    (hlen : xs.length=ds.length) :
    words (addWindow xs ds c).1 ∧
    (addWindow xs ds c).1.length=xs.length ∧
    (addWindow xs ds c).2≤1 ∧
    value (addWindow xs ds c).1+(addWindow xs ds c).2*B^xs.length=
      value xs+value ds+c := by
  induction xs generalizing ds c with
  | nil =>
    cases ds with
    | nil =>
      exact ⟨True.intro,rfl,hc,by simp [addWindow,value]⟩
    | cons d ds => simp at hlen
  | cons x xs ih =>
    cases ds with
    | nil => simp at hlen
    | cons d ds =>
      have hn : xs.length=ds.length := Nat.succ.inj (by simpa only [List.length_cons] using hlen)
      let s := x+d+c
      let t := addWindow xs ds (s/B)
      have hcarry : s/B≤1 := Nat.le_of_lt_succ
        ((Nat.div_lt_iff_lt_mul Bpos).2 (addSumBound x d c hx.1 hd.1 hc))
      obtain ⟨ht,hlen',hcb,he⟩ := ih ds (s/B) hx.2 hd.2 hcarry hn
      change words (s%B::t.1) ∧ (s%B::t.1).length=(x::xs).length ∧ t.2≤1 ∧
        value (s%B::t.1)+t.2*B^(x::xs).length=value (x::xs)+value (d::ds)+c
      refine ⟨⟨Nat.mod_lt _ Bpos,ht⟩,congrArg Nat.succ hlen',hcb,?_⟩
      calc
        value (s%B::t.1)+t.2*B^(x::xs).length
          = s%B+B*(value t.1+t.2*B^xs.length) := by
              simp only [value,List.length_cons,Nat.pow_succ,Nat.mul_add]; ac_rfl
        _ = s%B+B*(value xs+value ds+s/B) := by rw [he]
        _ = (s%B+B*(s/B))+B*value xs+B*value ds := by rw [Nat.mul_add,Nat.mul_add]; ac_rfl
        _ = value (x::xs)+value (d::ds)+c := by
              rw [Nat.mod_add_div s B]; unfold s; simp only [value]; ac_rfl

/-- Padding by one high zero changes storage but not mathematical value. -/
-- Human reading: A high zero has coefficient zero. Induction appends it without altering positional value.
theorem padZero_value (xs : List Nat) : value (xs++[0])=value xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp only [List.cons_append,value,ih]

-- Human reading: All prior words stay the same, and zero is below B. Induction proves boundedness.
theorem padZero_words (xs : List Nat) (h : words xs) : words (xs++[0]) := by
  induction xs with
  | nil => exact ⟨Bpos,True.intro⟩
  | cons x xs ih => exact ⟨h.1,ih h.2⟩

/-- Final borrow determines the sign of the exact subtraction. If it
    is zero, W≥aD. If one, aD>W, using only the result's capacity. -/
-- Human reading: If the final borrow is zero, W=z+aD. If it is one and W≥aD, then z+aD<cap+W contradicts the wrap identity.
theorem topBorrowSign (W D a z cap b : Nat) (hb : b≤1)
    (hz : z<cap) (he : W+b*cap = z+a*D) :
    (b=0 ↔ a*D≤W) := by
  constructor
  · intro h
    rw [h,Nat.zero_mul,Nat.add_zero] at he
    rw [he]; exact Nat.le_add_left _ _
  · intro h
    by_contra hn
    have h1 : b=1 := Nat.le_antisymm hb (Nat.succ_le_of_lt
      (Nat.pos_of_ne_zero hn))
    rw [h1,Nat.one_mul] at he
    have hlt : z+a*D < cap+W := Nat.add_lt_add_of_lt_of_le hz h
    rw [he.symm,Nat.add_comm W cap] at hlt
    exact (Nat.lt_irrefl _) hlt

def windowStep (a : Nat) (ds us : List Nat) : Nat × List Nat :=
  let t := mulSub a ds us 0 0
  if t.2=0 then (a,t.1)
  else (a-1,(addWindow t.1 (ds++[0]) 0).1)

/-- This is the C-shaped list step, not just the quotient oracle. Its
    borrow/add-back proof uses the two list identities above and the
    estimate bound to show exactly the Euclidean residual is stored. -/
-- Human reading: Use the borrow sign to identify a=q or q+1. If negative, adding D makes the exact residual plus one capacity, so one carry drops the capacity and returns r.
theorem windowStep_ok (ds us : List Nat) (q r a : Nat)
    (hd : words ds) (hu : words us) (hlen : us.length=ds.length+1)
    (ha : a<B) (hl : q≤a) (hh : a≤q+1)
    (hr : r<value ds) (hw : value us=value ds*q+r) :
    (windowStep a ds us).1=q ∧ value (windowStep a ds us).2=r ∧
    words (windowStep a ds us).2 ∧ (windowStep a ds us).2.length=us.length := by
  let t := mulSub a ds us 0 0
  obtain ⟨ht,htlen,hb,he⟩ := mulSub_ok a ds us 0 0 ha hd hu Bpos (by decide) hlen
  have htcap : value t.1<B^us.length := by
    have h := value_lt_capacity t.1 ht
    rw [htlen] at h
    exact h
  have he' : value us+t.2*B^us.length=value t.1+a*value ds := by
    simpa only [Nat.add_zero] using he
  let D := value ds
  let W := value us
  have hsign := topBorrowSign W D a (value t.1) (B^us.length) t.2 hb htcap he'
  have hcv := correctValue_eq D W q r a hr hw hl hh
  by_cases hnone : t.2=0
  · have hpos : a*D≤W := hsign.1 hnone
    have hv : a=q ∧ W-a*D=r := by
      rw [correctValue,if_pos hpos] at hcv
      exact ⟨congrArg Prod.fst hcv,congrArg Prod.snd hcv⟩
    have htval : value t.1=W-a*D := by
      have ht' : W=value t.1+a*D := by
        simpa only [hnone,Nat.zero_mul,Nat.add_zero] using he'
      calc
        value t.1 = (value t.1+a*D)-a*D := (Nat.add_sub_cancel _ _).symm
        _ = W-a*D := by rw [← ht']
    change (if t.2=0 then (a,t.1) else (a-1,(addWindow t.1 (ds++[0]) 0).1)).1=q ∧ _
    rw [if_pos hnone]
    exact ⟨hv.1,htval.trans hv.2,ht,htlen⟩
  · have hborrow : t.2=1 := Nat.le_antisymm hb
        (Nat.succ_le_of_lt (Nat.pos_of_ne_zero hnone))
    have hneg : ¬ a*D≤W := fun h => hnone (hsign.2 h)
    have haeq : a=q+1 := by
      have hqa : q<a := by
        by_contra hn
        have h1 : a*D≤q*D := Nat.mul_le_mul_right D (Nat.le_of_not_gt hn)
        have h2 : q*D≤W := by rw [hw,Nat.mul_comm q D]; exact Nat.le_add_right _ _
        exact hneg (Nat.le_trans h1 h2)
      exact Nat.le_antisymm hh (Nat.succ_le_of_lt hqa)
    have hf : r+B^us.length=value t.1+D := by
      have htmp : W+B^us.length=value t.1+a*D := by
        simpa only [hborrow,Nat.one_mul] using he'
      have hh' : D*q+(r+B^us.length)=D*q+(value t.1+D) := by
        calc
          D*q+(r+B^us.length) = W+B^us.length := by rw [hw]; ac_rfl
          _ = value t.1+a*D := htmp
          _ = D*q+(value t.1+D) := by rw [haeq,Nat.add_mul,Nat.one_mul]; ac_rfl
      exact Nat.add_left_cancel hh'
    have hpad : t.1.length=(ds++[0]).length := by
      rw [htlen,List.length_append,hlen]; rfl
    let u := addWindow t.1 (ds++[0]) 0
    obtain ⟨huw,hulen,huc,hue⟩ := addWindow_ok t.1 (ds++[0]) 0 ht
        (padZero_words ds hd) (by decide) hpad
    have huval : value u.1+u.2*B^us.length=r+B^us.length := by
      calc
        value u.1+u.2*B^us.length = value u.1+u.2*B^t.1.length := by rw [htlen]
        _ = value t.1+value (ds++[0])+0 := hue
        _ = r+B^us.length := by rw [padZero_value,Nat.add_zero,← hf]
    have huCap : value u.1<B^us.length := by
      have h := value_lt_capacity u.1 huw
      rw [hulen,htlen] at h
      exact h
    have huCarry : u.2=1 := by
      apply Nat.le_antisymm huc
      by_contra hn
      have hz : u.2=0 := Nat.eq_zero_of_le_zero (Nat.le_of_lt_succ (Nat.lt_of_not_ge hn))
      have heq : value u.1=r+B^us.length := by
        simpa only [hz,Nat.zero_mul,Nat.add_zero] using huval
      have hge : B^us.length≤value u.1 := by rw [heq]; exact Nat.le_add_left _ _
      exact (Nat.not_lt_of_ge hge) huCap
    have hrval : value u.1=r := by
      rw [huCarry,Nat.one_mul] at huval
      exact Nat.add_right_cancel huval
    change (if t.2=0 then (a,t.1) else (a-1,u.1)).1=q ∧ _
    rw [if_neg hnone,haeq,Nat.add_sub_cancel]
    exact ⟨rfl,hrval,huw,hulen.trans htlen⟩

/-- As in C, normalize to N+1 word windows even when the remainder's
    leading word is zero. n is N-2; the divisor is encoded in N words. -/
def wordNormalizedStep (D n W : Nat) : Nat × Nat :=
  let a := correctedDigit D W (B^n)
  let pair := windowStep a (digitsFixed (n+2) D) (digitsFixed (n+3) W)
  (pair.1,value pair.2)

-- Human reading: A positive base raised to a natural power is positive. Apply the core positivity law.
theorem powBpos (n : Nat) : 0<B^n := Nat.pow_pos Bpos

/-- The C-shaped window routine is an exact normalized quotient-digit
    function. All the positional encodings have their mathematical values
    and exact padded lengths, so the signed borrow proof applies. -/
-- Human reading: Encode D in N and W in N+1 words with exact values. Then apply the estimate and the C-shaped subtraction/add-back theorem.
theorem wordNormalizedStep_eq (D n W : Nat)
    (hn : half*(B*B^n)≤D) (hd : D<B^(n+2))
    (hw : W<B*D) :
    wordNormalizedStep D n W=(W/D,W%D) := by
  have hD : 0<D := Nat.lt_of_lt_of_le
    (Nat.mul_pos halfPos (Nat.mul_pos Bpos (powBpos n))) hn
  let q := W/D
  let r := W%D
  have hr : r<D := Nat.mod_lt _ hD
  have he : W=D*q+r := by
    rw [Nat.add_comm]; exact (Nat.mod_add_div W D).symm
  have hq : q<B := (Nat.div_lt_iff_lt_mul hD).2 hw
  have hBk := Nat.mul_pos Bpos (powBpos n)
  have htop : half≤D/(B*B^n) := (Nat.le_div_iff_mul_le hBk).2 hn
  obtain ⟨hl,hu⟩ := prefixSandwich W D q r (B*B^n) hBk hr he
  obtain ⟨ha,hb⟩ := estimateBounds q (D/(B*B^n)) (W/(B*B^n)) hq htop hl hu
  have hT : B≤D/(B^n) := by
    apply (Nat.le_div_iff_mul_le (powBpos n)).2
    calc
      B*B^n = 1*(B*B^n) := by rw [Nat.one_mul]
      _ ≤ half*(B*B^n) := Nat.mul_le_mul_right _ (by decide : 1≤half)
      _ ≤ D := hn
  obtain ⟨hL,hU⟩ := nextPrefix W D q r (B^n) (powBpos n) hr he
      (Nat.le_trans (Nat.succ_le_of_lt hq) hT)
  obtain ⟨hc,hc',_⟩ := twoTests (D/B^n) (W/B^n) _ q hL hU ha hb
  let a := correctedDigit D W (B^n)
  have hemb : estimate (D/(B*B^n)) (W/(B*B^n)) ≤ B-1 :=
    Nat.min_le_left _ _
  have hdec1 := decKeeps (D/B^n) (W/B^n) _ q hL ha
  have hdec2 := decKeeps (D/B^n) (W/B^n)
    (decIf (D/B^n) (W/B^n) (estimate (D/(B*B^n)) (W/(B*B^n))))
    q hL hdec1.1
  have ha' : a<B := Nat.lt_of_le_of_lt
    (Nat.le_trans hdec2.2 (Nat.le_trans hdec1.2 hemb)) (by decide : B-1<B)
  have hwu : W<B^(n+3) := by
    calc
      W<B*D := hw
      _ ≤ B*B^(n+2) := Nat.mul_le_mul_left B (Nat.le_of_lt hd)
      _ = B^(n+3) := by rw [show n+3=(n+2)+1 by rfl,Nat.pow_succ,Nat.mul_comm]
  let ds := digitsFixed (n+2) D
  let us := digitsFixed (n+3) W
  have hvd : value ds=D := fixed_value _ _ hd
  have hvu : value us=W := fixed_value _ _ hwu
  have hnlen : us.length=ds.length+1 := by rw [fixed_length,fixed_length]; rfl
  have hrr : r<value ds := by rw [hvd]; exact hr
  have hee : value us=value ds*q+r := by rw [hvu,hvd]; exact he
  obtain ⟨hq',hr',_,_⟩ := windowStep_ok ds us q r a
    (fixed_words _ _) (fixed_words _ _) hnlen ha' hc hc' hrr hee
  exact Prod.ext hq' hr'

/-- A normalized estimate never needs descending more than two
    successful decrements. For the C comparison, replacing the product
    a*T by a*d*B+a*e and subtracting a*d from H gives this exact identity. -/
-- Human reading: Expand T=dB+e and A=hB+u with h=ad+rem. Cancel adB from the two sides of the strict comparison.
theorem nextTestIdentity (a d e h rem u : Nat) (hh : h=a*d+rem) :
    a*(d*B+e)>h*B+u ↔ a*e>rem*B+u := by
  rw [hh,Nat.mul_add,Nat.add_mul]
  have h1 : a*(d*B)+a*e = (a*d)*B+a*e := by ac_rfl
  rw [h1,show (a*d)*B+rem*B+u = (a*d)*B+(rem*B+u) by ac_rfl]
  exact Nat.add_lt_add_iff_left _

/-- The short-circuit guard is exact: hrem≥B makes the right side at
    least B², while both factors on the left are bounded words. -/
-- Human reading: With rem≥B the right side is at least B². The two bounded left words have product less than B².
theorem shortCircuit (a e rem u : Nat) (ha : a<B) (he : e<B) (hr : B≤rem) :
    a*e≤rem*B+u := by
  calc
    a*e ≤ B*B := Nat.mul_le_mul (Nat.le_of_lt ha) (Nat.le_of_lt he)
    _ ≤ rem*B := Nat.mul_le_mul_right B hr
    _ ≤ rem*B+u := Nat.le_add_right _ _

/-- Horner reading from most significant to least significant word.
    Accumulation into a reversed quotient list is the C descending loop. -/
def horner : List Nat → Nat → Nat
  | [], p => p
  | x::xs, p => horner xs (p*B+x)

-- Human reading: Reading concatenated digits first consumes xs and then ys. Induction on xs proves the concatenation formula.
theorem horner_append (xs ys : List Nat) (p : Nat) :
    horner (xs++ys) p=horner ys (horner xs p) := by
  induction xs generalizing p with
  | nil => rfl
  | cons x xs ih => exact ih (p*B+x)

-- Human reading: Read the high suffix before the low word using the append lemma. Induction gives pB^length+value xs.
theorem horner_reverse (xs : List Nat) (p : Nat) :
    horner xs.reverse p=p*B^xs.length+value xs := by
  induction xs with
  | nil => simp [horner,value]
  | cons x xs ih =>
    rw [List.reverse_cons,horner_append,ih]
    simp only [horner,value,List.length_cons,Nat.pow_succ,Nat.add_mul]
    ac_rfl

def scan (f : Nat → Nat × Nat) : List Nat → List Nat → Nat → List Nat × Nat
  | [], qs, r => (qs,r)
  | x::xs, qs, r =>
    let pair := f (r*B+x)
    scan f xs (pair.1::qs) pair.2

/-- appending a word to a prefix remainder maintains W<BD. Since the
    next digit x<B, W is less than (r+1)B, not merely at most it. -/
-- Human reading: r+1≤D, and x<B. Therefore rB+x<(r+1)B≤DB.
theorem windowBound (D r x : Nat) (hr : r<D) (hx : x<B) :
    r*B+x<B*D := by
  calc
    r*B+x < r*B+B := Nat.add_lt_add_left hx _
    _ = (r+1)*B := by rw [Nat.add_mul,Nat.one_mul]
    _ ≤ D*B := Nat.mul_le_mul_right B (Nat.succ_le_of_lt hr)
    _ = B*D := Nat.mul_comm _ _

/-- General scan induction, with the quotient-digit lemma as its explicit
    induction parameter. It is instantiated below, never assumed for the final
    division theorem. The accumulator appends each quotient word to its head. -/
-- Human reading: At each high-to-low step the checked digit and remainder reconstruct rB+x. Prefixing the quotient list preserves D times quotient plus remainder, by induction.
theorem scan_ok (D : Nat) (f : Nat → Nat × Nat) (hd : 0<D)
    (hf : ∀ W : Nat, W<B*D → f W=(W/D,W%D))
    (xs qs : List Nat) (r : Nat) (hx : words xs) (hq : words qs) (hr : r<D) :
    D*value (scan f xs qs r).1+(scan f xs qs r).2=
      horner xs (D*value qs+r) ∧
    (scan f xs qs r).2<D ∧ words (scan f xs qs r).1 ∧
    (scan f xs qs r).1.length=qs.length+xs.length := by
  induction xs generalizing qs r with
  | nil => exact ⟨rfl,hr,hq,by simp [scan]⟩
  | cons x xs ih =>
    let W := r*B+x
    have hW : W<B*D := windowBound D r x hr hx.1
    have hqd : W/D<B := (Nat.div_lt_iff_lt_mul hd).2 hW
    have hrr := Nat.mod_lt W hd
    have hsplit : D*value (W/D::qs)+W%D = (D*value qs+r)*B+x := by
      calc
        D*value (W/D::qs)+W%D = (W%D+D*(W/D))+D*(B*value qs) := by
          simp only [value,Nat.mul_add]; ac_rfl
        _ = W+D*(B*value qs) := by rw [Nat.mod_add_div W D]
        _ = (D*value qs+r)*B+x := by
          unfold W; rw [Nat.add_mul]; ac_rfl
    have h := ih (W/D::qs) (W%D) hx.2 ⟨hqd,hq⟩ hrr
    -- Alternative elaboration: change f(r*B+x) to f W before rewriting.
    simp only [scan,show f (r*B+x)=(W/D,W%D) from hf W hW]
    rw [hsplit] at h
    exact ⟨h.1,h.2.1,h.2.2.1,by
      calc
        (scan f xs (W/D::qs) (W%D)).1.length = (W/D::qs).length+xs.length := h.2.2.2
        _ = qs.length+(x::xs).length := by simp only [List.length_cons]; ac_rfl⟩

/-- The separately proved C one-word path uses direct word-sized
    division of W; the same scan invariant applies. -/
def oneWordStep (D W : Nat) : Nat × Nat := (W/D,W%D)

/-- The C normalized scan starts with the high prefix U/B^Q; the low Q
    words are subsequently visited in descending order. This skips only
    quotient digits known to be zero. -/
def normalizedScan (D n Q U : Nat) : List Nat × Nat :=
  scan (wordNormalizedStep D n) (digitsFixed Q (U%B^Q)).reverse [] (U/B^Q)

-- Human reading: Appending bounded lists does not change their existing words. Induction on the first list establishes the result.
theorem words_append (xs ys : List Nat) (hx : words xs) (hy : words ys) :
    words (xs++ys) := by
  induction xs with
  | nil => exact hy
  | cons x xs ih => exact ⟨hx.1,ih hx.2⟩

-- Human reading: Reverse recursively appends one bounded word. Apply the append lemma and induction.
theorem words_reverse (xs : List Nat) (hx : words xs) : words xs.reverse := by
  induction xs with
  | nil => exact True.intro
  | cons x xs ih =>
    rw [List.reverse_cons]
    exact words_append _ _ (ih hx.2) ⟨hx.1,True.intro⟩

-- Human reading: Use direct quotient and remainder as the digit step. The scan invariant starts at zero and reconstructs xs.
theorem oneWordWhole (D : Nat) (xs : List Nat) (hd : 0<D) (hx : words xs) :
    D*value (scan (oneWordStep D) xs.reverse [] 0).1+
      (scan (oneWordStep D) xs.reverse [] 0).2=value xs ∧
    (scan (oneWordStep D) xs.reverse [] 0).2<D := by
  have hrev := words_reverse xs hx
  have hs := scan_ok D (oneWordStep D) hd (fun _ _ => rfl) xs.reverse [] 0 hrev True.intro hd
  refine ⟨?_,hs.2.1⟩
  calc
    D*value (scan (oneWordStep D) xs.reverse [] 0).1+
      (scan (oneWordStep D) xs.reverse [] 0).2
      = horner xs.reverse (D*value []+0) := hs.1
    _ = value xs := by simp only [horner_reverse,value,Nat.mul_zero,Nat.zero_mul,Nat.zero_add,Nat.add_zero]

-- Human reading: Initialize the prefix remainder at U/B^Q and feed the Q lower digits. The Horner identity and Euclidean split of U reconstruct U and bound its remainder.
theorem normalizedScan_ok (D n Q U : Nat)
    (hn : half*(B*B^n)≤D) (hd : D<B^(n+2))
    (hu : U<D*B^Q) :
    D*value (normalizedScan D n Q U).1+(normalizedScan D n Q U).2=U ∧
    (normalizedScan D n Q U).2<D ∧ words (normalizedScan D n Q U).1 ∧
    (normalizedScan D n Q U).1.length=Q := by
  have hD : 0<D := Nat.lt_of_lt_of_le (Nat.mul_pos halfPos (Nat.mul_pos Bpos (powBpos n))) hn
  have hr0 : U/B^Q<D := (Nat.div_lt_iff_lt_mul (powBpos Q)).2 hu
  let low := digitsFixed Q (U%B^Q)
  have hlow : words low := fixed_words _ _
  have hval : value low=U%B^Q := fixed_value _ _ (Nat.mod_lt U (powBpos Q))
  have hlen : low.length=Q := fixed_length _ _
  have hs := scan_ok D (wordNormalizedStep D n) hD
    (fun W hW => wordNormalizedStep_eq D n W hn hd hW)
    low.reverse [] (U/B^Q) (words_reverse low hlow) True.intro hr0
  unfold normalizedScan
  refine ⟨?_,hs.2.1,hs.2.2.1,?_⟩
  · calc
      _ = horner low.reverse (D*value []+U/B^Q) := hs.1
      _ = U%B^Q+B^Q*(U/B^Q) := by
        rw [horner_reverse,hlen,hval]
        simp only [value,Nat.mul_zero,Nat.zero_add]
        ac_rfl
      _ = U := Nat.mod_add_div U (B^Q)
  · simpa only [List.length_nil,Nat.zero_add,List.length_reverse,hlen] using hs.2.2.2

/-- Updating the jth window leaves low unvisited words unchanged.
    This value identity is precisely the C buffer invariant: once a high
    window is replaced, its old value is accounted for by qD B^j. -/
-- Human reading: Expand W=Dq+r and multiply by the place B^j. The lower words remain low unchanged.
theorem replaceWindow (D W q r low j : Nat) (hW : W=D*q+r) :
    W*B^j+low=D*(q*B^j)+(r*B^j+low) := by
  rw [hW,Nat.add_mul]; ac_rfl

/-- Fixed-size digits have unique contents, not only a matching value.
    Split by the low digit using the bounded remainder theorem, then
    induct on the suffix. This identifies the C padded windows. -/
-- Human reading: A bounded low digit is the unique remainder modulo B. Values of the remaining tails are unique quotients; induction identifies each list.
theorem fixed_unique (xs ys : List Nat) (hx : words xs) (hy : words ys)
    (hlen : xs.length=ys.length) (hv : value xs=value ys) : xs=ys := by
  induction xs generalizing ys with
  | nil =>
    cases ys with
    | nil => rfl
    | cons y ys => simp at hlen
  | cons x xs ih =>
    cases ys with
    | nil => simp at hlen
    | cons y ys =>
      obtain ⟨ha,hb⟩ := twoEuclidean (value (x::xs)) B (value xs) x (value ys) y
        Bpos hx.1 hy.1 (by simp only [value]; ac_rfl) (by rw [hv]; simp only [value]; ac_rfl)
      exact congrArg₂ List.cons hb (ih ys hx.2 hy.2 (Nat.succ.inj hlen) ha)

/-- Scale left by repeatedly doubling the top word until normalization
    succeeds. 31 fuel suffices for any positive uint32 word. -/
def shiftChoice : Nat → Nat → Nat
  | 0, _ => 0
  | fuel+1, top =>
    if half≤top then 0 else shiftChoice fuel (top+top)+1

-- Human reading: Expanding the successor exponent multiplies by two. Distributing that factor gives (top+top)2^n.
theorem doublePow (top n : Nat) :
    top*2^(n+1)=(top+top)*2^n := by
  calc
    top*2^(n+1)=top*(2^n*2) := by rw [Nat.pow_succ]
    _ = (top*2^n)*(1+1) := (Nat.mul_assoc top (2^n) 2).symm
    _ = top*2^n+top*2^n := by rw [Nat.mul_add,Nat.mul_one]
    _ = (top+top)*2^n := (Nat.add_mul _ _ _).symm

-- Human reading: A normalized top stops; otherwise double it and consume one fuel. Fuel suffices by the doubled product premise and doubling keeps the top below B.
theorem shiftChoice_ok (fuel top : Nat) (ht : top<B)
    (hsuff : half≤top*2^fuel) :
    shiftChoice fuel top≤fuel ∧
    half≤top*2^(shiftChoice fuel top) ∧ top*2^(shiftChoice fuel top)<B := by
  induction fuel generalizing top with
  | zero =>
    exact ⟨by decide,by simpa [shiftChoice] using hsuff,by simpa [shiftChoice] using ht⟩
  | succ fuel ih =>
    unfold shiftChoice
    split
    next h =>
      simp only [Nat.pow_zero,Nat.mul_one]
      exact ⟨Nat.zero_le _,h,ht⟩
    next h =>
      have hlt : top<half := Nat.lt_of_not_ge h
      have h2 : top+top<B := by rw [← halfDouble]; exact Nat.add_lt_add hlt hlt
      have h3 : half≤(top+top)*2^fuel := by
        calc
          half≤top*2^(fuel+1) := hsuff
          _ = (top+top)*2^fuel := doublePow top fuel
      obtain ⟨hl,hm,hu⟩ := ih (top+top) h2 h3
      have he := doublePow top (shiftChoice fuel (top+top))
      rw [he]
      exact ⟨Nat.succ_le_succ hl,hm,hu⟩

-- Human reading: A positive top times 2^31 reaches half. Apply the fuel induction with 31.
theorem normalizationChoice (top : Nat) (hpos : 1≤top) (ht : top<B) :
    shiftChoice 31 top≤31 ∧ half≤top*2^(shiftChoice 31 top) ∧
      top*2^(shiftChoice 31 top)<B :=
  shiftChoice_ok 31 top ht (by
    calc
      half = 1*2^31 := by decide
      _ ≤ top*2^31 := Nat.mul_le_mul_right _ hpos)

/-- A power of two divides B when its exponent is at most 32.
    Thus top*scale<B implies (top+1)*scale≤B, so normalization cannot
    grow the divisor by a word even after lower carries are included. -/
-- Human reading: The power 2^s divides B because s≤32. If top times it is strictly below B, then top+1 times it is at most B.
theorem scaleBound (top s : Nat) (hs : s≤32)
    (ht : top*2^s<B) : (top+1)*2^s≤B := by
  have hpow : B=2^(32-s)*2^s := by
    rw [← Nat.pow_add,Nat.sub_add_cancel hs]; decide
  have htp : top<2^(32-s) := by
    by_contra hn
    have hh : (2^(32-s))*2^s≤top*2^s := Nat.mul_le_mul_right _ (Nat.le_of_not_gt hn)
    rw [← hpow] at hh
    exact (Nat.not_lt_of_ge hh) ht
  rw [hpow]
  exact Nat.mul_le_mul_right _ (Nat.succ_le_of_lt htp)

def normScale (V n : Nat) : Nat :=
  2^(shiftChoice 31 (V/B^(n+1)))

-- Human reading: Extract the original top via division by K. The normalized top times K is a lower bound; (top+1) times scale is at most B, giving the strict original N-word upper bound.
theorem normalizedDivisor (V n : Nat) (hl : B^(n+1)≤V) (hu : V<B^(n+2)) :
    0<normScale V n ∧
    half*(B*B^n)≤V*normScale V n ∧ V*normScale V n<B^(n+2) := by
  let K := B^(n+1)
  let d := V/K
  let s := shiftChoice 31 d
  let t := 2^s
  have hK : 0<K := powBpos _
  have hd1 : 1≤d := (Nat.le_div_iff_mul_le hK).2 (by simpa only [Nat.one_mul] using hl)
  have hdB : d<B := (Nat.div_lt_iff_lt_mul hK).2 (by
    simpa only [K,Nat.pow_succ,Nat.mul_comm B (B^(n+1))] using hu)
  obtain ⟨hs,hlo,hhi⟩ := normalizationChoice d hd1 hdB
  have ht : 0<t := Nat.pow_pos (by decide : 0<2)
  have hupper := scaleBound d s (Nat.le_trans hs (by decide : 31≤32)) hhi
  have hkEq : K=B*B^n := by simp only [K,Nat.pow_succ,Nat.mul_comm]
  refine ⟨ht,?_,?_⟩
  · change half*(B*B^n)≤V*t
    calc
      half*(B*B^n) = half*K := by rw [hkEq]
      _ ≤ (d*t)*K := Nat.mul_le_mul_right K hlo
      _ = (K*d)*t := by ac_rfl
      _ ≤ V*t := Nat.mul_le_mul_right t (floorLower V K)
  · change V*t<B^(n+2)
    calc
      V*t < (K*(d+1))*t := Nat.mul_lt_mul_of_pos_right (floorUpper V K hK) ht
      _ = ((d+1)*t)*K := by ac_rfl
      _ ≤ B*K := Nat.mul_le_mul_right K hupper
      _ = B^(n+2) := by rw [show n+2=(n+1)+1 by rfl,Nat.pow_succ,Nat.mul_comm]; rfl

/-- Normalization scaling cancels exactly. From X*t = (V*t)*q+r,
    infer Vq≤X, replace X by Vq+(X−Vq), and cancel the common product.
    The residual is divisible by t without a rounding assumption. -/
-- Human reading: Positivity of scale permits cancellation of X and Vq after scaling. The remaining scaled residue equals scale times X−Vq, and the bound implies that ordinary residue is below V.
theorem denorm (X V t q r : Nat) (ht : 0<t) (hr : r<V*t)
    (he : X*t=(V*t)*q+r) :
    X=V*q+r/t ∧ r/t<V ∧ r%t=0 := by
  have hq : V*q≤X := by
    by_contra hn
    have hlt : X*t<(V*q)*t := Nat.mul_lt_mul_of_pos_right (Nat.lt_of_not_ge hn) ht
    have hh : (V*q)*t≤X*t := by
      rw [he,show V*q*t=V*t*q by ac_rfl]
      exact Nat.le_add_right _ _
    exact (Nat.not_lt_of_ge hh) hlt
  let R := X-V*q
  have hX : X=V*q+R := splitSub X (V*q) hq
  have hrEq : r=R*t := by
    have htmp : (V*t)*q+r=(V*t)*q+R*t := by
      calc
        (V*t)*q+r = X*t := he.symm
        _ = (V*q+R)*t := congrArg (fun z => z*t) hX
        _ = (V*t)*q+R*t := by rw [Nat.add_mul]; ac_rfl
    exact Nat.add_left_cancel htmp
  have hRV : R<V := by
    by_contra hn
    have hh : V*t≤R*t := Nat.mul_le_mul_right _ (Nat.le_of_not_gt hn)
    rw [← hrEq] at hh
    exact (Nat.not_lt_of_ge hh) hr
  obtain ⟨hqR,hr0⟩ := euclideanUnique r t R 0 ht ht
    (by rw [hrEq,Nat.add_zero,Nat.mul_comm])
  exact ⟨by rw [← hqR]; exact hX,by rw [← hqR]; exact hRV,hr0.symm⟩

/-- Whole normalized long division. Q=M−N+1. The caller's canonical
    lengths imply X<B^(Q+n+1) and V≥B^(n+1); this makes the skipped high
    prefix <D. Right-shifting the final residual cancels the same scale. -/
def longDivision (X V n Q : Nat) : List Nat × Nat :=
  let t := normScale V n
  let qr := normalizedScan (V*t) n Q (X*t)
  (qr.1,qr.2/t)

-- Human reading: Original length bounds give X<VB^Q, preserved by scaling. Apply normalized scan and exact cancellation of the scale.
theorem longDivision_ok (X V n Q : Nat)
    (hX : X<B^(Q+n+1)) (hl : B^(n+1)≤V) (hu : V<B^(n+2)) :
    X=V*value (longDivision X V n Q).1+(longDivision X V n Q).2 ∧
    (longDivision X V n Q).2<V := by
  let t := normScale V n
  obtain ⟨ht,hn,hd⟩ := normalizedDivisor V n hl hu
  have hU : X*t<(V*t)*B^Q := by
    calc
      X*t<B^(Q+n+1)*t := Nat.mul_lt_mul_of_pos_right hX ht
      _ = (B^(n+1)*B^Q)*t := by
        rw [show Q+n+1=(n+1)+Q by ac_rfl,Nat.pow_add]
      _ ≤ (V*B^Q)*t := Nat.mul_le_mul_right t (Nat.mul_le_mul_right _ hl)
      _ = (V*t)*B^Q := by ac_rfl
  obtain ⟨he,hr,_,_⟩ := normalizedScan_ok (V*t) n Q (X*t) hn hd hU
  obtain ⟨h1,h2,_⟩ := denorm X V t _ _ ht hr he.symm
  exact ⟨h1,h2⟩

/-- Left normalization loop on limbs, with the extra carry word retained.
    Each step emits exactly the low part of x*t+c, passing the high part. -/
def leftShiftWords (t : Nat) : List Nat → Nat → List Nat
  | [], c => [c]
  | x::xs, c =>
    let z := x*t+c
    z%B :: leftShiftWords t xs (z/B)

-- Human reading: Split x*t+c into low and high by B. Induction recombines the high part with scaling of the suffix.
theorem leftShiftValue (t : Nat) (xs : List Nat) (c : Nat) :
    value (leftShiftWords t xs c)=value xs*t+c := by
  induction xs generalizing c with
  | nil => simp [leftShiftWords,value]
  | cons x xs ih =>
    let z := x*t+c
    calc
      value (leftShiftWords t (x::xs) c) = z%B+B*value (leftShiftWords t xs (z/B)) := rfl
      _ = z%B+B*(value xs*t+z/B) := by rw [ih]
      _ = (z%B+B*(z/B))+B*(value xs*t) := by rw [Nat.mul_add]; ac_rfl
      _ = value (x::xs)*t+c := by rw [Nat.mod_add_div z B]; unfold z; simp only [value,Nat.add_mul]; ac_rfl

-- Human reading: Each product sum fits 64 bits, so both output word and carried word fit B. Induction adds one slot per input, retaining the final carry.
theorem leftShiftWordsOk (t : Nat) (xs : List Nat) (c : Nat)
    (ht : t<B) (hx : words xs) (hc : c<B) :
    words (leftShiftWords t xs c) ∧ (leftShiftWords t xs c).length=xs.length+1 := by
  induction xs generalizing c with
  | nil => exact ⟨⟨hc,True.intro⟩,rfl⟩
  | cons x xs ih =>
    let z := x*t+c
    have hz : z<B*B := product64 x t c hx.1 ht hc
    have hq : z/B<B := (Nat.div_lt_iff_lt_mul Bpos).2 hz
    obtain ⟨hw,hl⟩ := ih (z/B) hx.2 hq
    exact ⟨⟨Nat.mod_lt _ Bpos,hw⟩,congrArg Nat.succ hl⟩

/-- Quotient by a small factor t dividing the word base. A word's own
    remainder is the low remainder of the whole suffix. Uniqueness
    identifies this fact rather than trusting a bitwise cast. -/
-- Human reading: Because B=t*f, only the low word contributes to the remainder modulo t. The displayed quotient plus bounded remainder is unique.
theorem modHead (x : Nat) (xs : List Nat) (t f : Nat)
    (ht : 0<t) (hbase : B=t*f) :
    value (x::xs)%t=x%t := by
  have he : value (x::xs)=t*(x/t+f*value xs)+x%t := by
    calc
      value (x::xs)=x+B*value xs := rfl
      _ = (x%t+t*(x/t))+B*value xs := by
        -- rewrite the displayed occurrence of x using the split identity.
        exact congrArg (fun n => n+B*value xs) (Nat.mod_add_div x t).symm
      _ = t*(x/t+f*value xs)+x%t := by rw [hbase,Nat.mul_add]; ac_rfl
  exact (euclideanUnique _ t _ _ ht (Nat.mod_lt x ht) he).2.symm

def headWord : List Nat → Nat
  | [] => 0
  | x::_ => x

def rightShiftWords (t f : Nat) : List Nat → List Nat
  | [] => []
  | x::xs => (x/t+(headWord xs%t)*f)::rightShiftWords t f xs

/-- The adjacent high limb supplies exactly the missing low-place
    digits after dividing by the scale. This is the mathematical form
    of C's guarded pair of disjoint shifts at denormalization. -/
-- Human reading: The low part comes from x/t and the next limb remainder times f. Induction and the Euclidean decomposition of the tail reconstruct exact division by t.
theorem rightShiftValue (t f : Nat) (xs : List Nat)
    (ht : 0<t) (hbase : B=t*f) :
    value (rightShiftWords t f xs)=value xs/t := by
  induction xs with
  | nil => simp [rightShiftWords,value]
  | cons x xs ih =>
    have hm : value xs%t=headWord xs%t := by
      cases xs with
      | nil => rfl
      | cons y ys => exact modHead y ys t f ht hbase
    have he : value (x::xs)=t*(x/t+f*value xs)+x%t := by
      calc
        value (x::xs)=x+B*value xs := rfl
        _ = (x%t+t*(x/t))+B*value xs :=
          congrArg (fun n => n+B*value xs) (Nat.mod_add_div x t).symm
        _ = t*(x/t+f*value xs)+x%t := by rw [hbase,Nat.mul_add]; ac_rfl
    have hq := (euclideanUnique _ t _ _ ht (Nat.mod_lt x ht) he).1
    calc
      value (rightShiftWords t f (x::xs))
        = (x/t+(headWord xs%t)*f)+B*value (rightShiftWords t f xs) := rfl
      _ = (x/t+(value xs%t)*f)+B*(value xs/t) := by rw [ih,hm]
      _ = x/t+f*(value xs%t+t*(value xs/t)) := by rw [hbase,Nat.mul_add]; ac_rfl
      _ = value (x::xs)/t := by rw [Nat.mod_add_div (value xs) t]; exact hq

/-- Preserve low zeros but remove precisely a top zero suffix. A zero
    output uses one word, in contrast to the private empty auxiliary. -/
def trimAux : List Nat → List Nat
  | [] => []
  | x::xs =>
    match trimAux xs with
    | [] => if x=0 then [] else [x]
    | y::ys => x::y::ys

def trim (xs : List Nat) : List Nat :=
  match trimAux xs with
  | [] => [0]
  | y::ys => y::ys

-- Human reading: An empty trimmed suffix had value zero, and a removed low word is then also zero. Otherwise retain the current word and use the inductive tail value.
theorem trimAux_value (xs : List Nat) : value (trimAux xs)=value xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    cases h : trimAux xs with
    | nil =>
      have hs : value xs=0 := by rw [← ih,h]; rfl
      unfold trimAux
      rw [h]
      by_cases hz : x=0
      · rw [if_pos hz]; simp only [value,hz,hs,Nat.mul_zero,Nat.add_zero]
      · rw [if_neg hz]; simp only [value,hs,Nat.mul_zero,Nat.add_zero]
    | cons y ys =>
      have hs : value (y::ys)=value xs := by simpa only [h] using ih
      unfold trimAux; rw [h]; change x+B*value (y::ys)=x+B*value xs; rw [hs]

-- Human reading: Replacing the empty auxiliary by [0] preserves zero. A nonempty auxiliary is unchanged.
theorem trim_value (xs : List Nat) : value (trim xs)=value xs := by
  have h := trimAux_value xs
  unfold trim
  cases hh : trimAux xs with
  | nil => simpa only [hh,value,Nat.mul_zero,Nat.zero_add] using h
  | cons y ys => simpa only [hh] using h

-- Human reading: The auxiliary either removes zero or retains an existing bounded word and bounded tail. Induction proves the result.
theorem trimAux_words (xs : List Nat) (hw : words xs) : words (trimAux xs) := by
  induction xs with
  | nil => exact True.intro
  | cons x xs ih =>
    have ht := ih hw.2
    unfold trimAux
    cases h : trimAux xs with
    | nil =>
      by_cases hz : x=0
      · rw [if_pos hz]; exact True.intro
      · rw [if_neg hz]; exact ⟨hw.1,True.intro⟩
    | cons y ys =>
      exact ⟨hw.1,by rw [h] at ht; exact ht⟩

-- Human reading: The only new word is zero when the auxiliary is empty. Otherwise all words have already been proved bounded.
theorem trim_words (xs : List Nat) (hw : words xs) : words (trim xs) := by
  unfold trim
  have h := trimAux_words xs hw
  cases hh : trimAux xs with
  | nil => exact ⟨Bpos,True.intro⟩
  | cons y ys => exact hh ▸ h

-- Human reading: The empty branch returns [0]. The nonempty branch returns an existing nonempty list.
theorem trim_nonempty (xs : List Nat) : trim xs≠[] := by
  unfold trim
  split <;> intro h <;> cases h

/-- Canonical positive divisor by top word nonzero; the canonical zero
    input is permitted as the numerator. This value inequality is the exact
    length premise used for nx<nv and for the number of quotient words. -/
def topNonzero : List Nat → Prop
  | [] => False
  | x::[] => x≠0
  | _::y::ys => topNonzero (y::ys)

-- Human reading: The one-word positive top is at least one. For a longer list the induction lower bound on its tail grows by B.
theorem topLower (xs : List Nat) (ht : topNonzero xs) :
    B^(xs.length-1)≤value xs := by
  induction xs with
  | nil => exact False.elim ht
  | cons x xs ih =>
    cases xs with
    | nil => simpa [value] using (Nat.succ_le_of_lt (Nat.pos_of_ne_zero ht))
    | cons y ys =>
      have hs := ih ht
      calc
        B^((x::y::ys).length-1)=B*B^((y::ys).length-1) := by
          simp only [List.length_cons,Nat.add_sub_cancel,Nat.pow_succ,Nat.mul_comm]
        _ ≤ B*value (y::ys) := Nat.mul_le_mul_left _ hs
        _ ≤ value (x::y::ys) := Nat.le_add_left _ _

-- Human reading: Starting with equal exponents, each successor multiplies by B≥1. Induction on the order proof gives monotonicity.
theorem powMono (m n : Nat) (h : m≤n) : B^m≤B^n := by
  induction h with
  | refl => exact Nat.le_refl _
  | step h ih =>
    apply Nat.le_trans ih
    rw [Nat.pow_succ]
    calc
      B^_ = B^_*1 := (Nat.mul_one _).symm
      _ ≤ B^_*B := Nat.mul_le_mul_left _ (by decide : 1≤B)

/-- Complete candidate, with the same three C branches and same quotient
    window count. The mathematical function is totalized on invalid inputs;
    its correctness theorem is restricted to the admitted natural carrier. -/
def divmod (xs ds : List Nat) : List Nat × List Nat :=
  if xs.length<ds.length then ([0],xs)
  else
    match ds.length with
    | 0 => ([0],[0])
    | 1 =>
      let pair := scan (oneWordStep (value ds)) xs.reverse [] 0
      (trim pair.1,[pair.2])
    | n+2 =>
      let Q := xs.length-(n+2)+1
      let pair := longDivision (value xs) (value ds) n Q
      (trim pair.1,trim (digitsFixed (n+2) pair.2))

-- Alternative elaboration: split on ds directly into [], [d], and d0::d1::tail;
-- simp only the corresponding length and rewrite Q+n+1=M. No altered premise.
-- Human reading: The shorter numerator path is correct from the capacity and top bounds. The one-word and normalized paths use the respective scan results; the final trimmed encodings preserve values.
theorem divmod_ok (xs ds : List Nat) (hx : words xs) (hd : words ds)
    (hnx : 0<xs.length) (ht : topNonzero ds) :
    let qr := divmod xs ds
    value xs=value ds*value qr.1+value qr.2 ∧ value qr.2<value ds := by
  have hD : 0<value ds := Nat.lt_of_lt_of_le (powBpos _) (topLower ds ht)
  have hXcap := value_lt_capacity xs hx
  have hDcap := value_lt_capacity ds hd
  unfold divmod
  split
  next hsmall =>
    have hpow : B^xs.length≤B^(ds.length-1) :=
      powMono _ _ (Nat.le_sub_of_add_le (Nat.succ_le_of_lt hsmall))
    exact ⟨by simp [value],Nat.lt_of_lt_of_le hXcap (Nat.le_trans hpow (topLower ds ht))⟩
  next hlarge =>
    have hlen : ds.length≤xs.length := Nat.le_of_not_gt hlarge
    cases hnv : ds.length with
    | zero =>
      have hnonempty : ds≠[] := fun hh => by rw [hh] at ht; exact ht
      have hnil : ds=[] := by
        cases ds with
        | nil => rfl
        | cons d ds => simp at hnv
      exact False.elim (hnonempty hnil)
    | succ m =>
      cases m with
      | zero =>
        obtain ⟨hval,hrem⟩ := oneWordWhole (value ds) xs hD hx
        simp only [hnv]
        refine ⟨?_,?_⟩
        · simp only [trim_value,value,Nat.mul_zero,Nat.add_zero]
          exact hval.symm
        · simpa only [value,Nat.mul_zero,Nat.add_zero] using hrem
      | succ n =>
        have he : ds.length=n+2 := hnv
        let Q := xs.length-(n+2)+1
        have hle : n+2≤xs.length := by rw [← he]; exact hlen
        have hQ : Q+n+1=xs.length := by
          unfold Q
          calc
            (xs.length-(n+2)+1)+n+1 = xs.length-(n+2)+(n+2) := by ac_rfl
            _ = xs.length := Nat.sub_add_cancel hle
        have hcap : value xs<B^(Q+n+1) := by rw [hQ]; exact hXcap
        have hlow : B^(n+1)≤value ds := by
          have h := topLower ds ht
          rw [he] at h
          exact h
        have hhigh : value ds<B^(n+2) := by rw [he] at hDcap; exact hDcap
        let pair := longDivision (value xs) (value ds) n Q
        obtain ⟨hv,hr⟩ := longDivision_ok (value xs) (value ds) n Q hcap hlow hhigh
        have hrCap : pair.2<B^(n+2) := Nat.lt_trans hr hhigh
        simp only [hnv]
        change value xs=value ds*value (trim pair.1)+value (trim (digitsFixed (n+2) pair.2)) ∧
          value (trim (digitsFixed (n+2) pair.2))<value ds
        rw [trim_value,trim_value,fixed_value _ _ hrCap]
        exact ⟨hv,hr⟩

-- Human reading: The preceding result gives an exact bounded Euclidean pair. Positivity of D and the uniqueness theorem identify division and remainder.
theorem divmod_quotient_remainder_unique (xs ds : List Nat) (hx : words xs) (hd : words ds)
    (hnx : 0<xs.length) (ht : topNonzero ds) :
    value (divmod xs ds).1=value xs/value ds ∧ value (divmod xs ds).2=value xs%value ds := by
  obtain ⟨he,hr⟩ := divmod_ok xs ds hx hd hnx ht
  exact euclideanUnique _ _ _ _ (Nat.lt_of_le_of_lt (Nat.zero_le _) hr) hr he

/- Word bounds specifically needed by the sealed C text. -/
/-- Combining two words never needs a machine type wider than 64 bits. -/
-- Human reading: The largest pair of bounded words is B²−1. Equivalently hi B+lo < (hi+1)B≤B².
theorem pair64 (hi lo : Nat) (hh : hi<B) (hl : lo<B) : hi*B+lo<2^64 := by
  rw [← Bsq64]
  calc
    hi*B+lo < hi*B+B := Nat.add_lt_add_left hl _
    _ = (hi+1)*B := by rw [Nat.add_mul,Nat.one_mul]
    _ ≤ B*B := Nat.mul_le_mul_right _ (Nat.succ_le_of_lt hh)

/-- In the single-word path, the combined input is below B*D, hence
    the quotient word fits, and the remainder is smaller than D. -/
-- Human reading: The incoming remainder is below the one-word divisor, hence also below B. Pair bound and the next-window bound establish all three inequalities.
theorem oneWord64 (r x D : Nat) (hr : r<D) (hd : D<B) (hx : x<B) :
    r*B+x<2^64 ∧ (r*B+x)/D<B ∧ (r*B+x)%D<D := by
  have hD := Nat.lt_of_le_of_lt (Nat.zero_le _) hr
  have hW := windowBound D r x hr hx
  exact ⟨pair64 r x (Nat.lt_trans hr hd) hx,
    (Nat.div_lt_iff_lt_mul hD).2 hW,Nat.mod_lt _ hD⟩

/-- A shift by at most 31 fits even with the low carry, because t is
    a bounded word and the carry is another bounded word. -/
-- Human reading: s≤31 gives a scaling factor ≤2^31<B. The multiply-plus-carry bound applies to that factor.
theorem shift64 (x carry s : Nat) (hx : x<B) (hc : carry<B) (hs : s≤31) :
    x*2^s+carry<2^64 := by
  have hp : ∀ m n : Nat, m≤n → (2:Nat)^m≤2^n := by
    intro m n h
    induction h with
    | refl => exact Nat.le_refl _
    | step h ih =>
      apply Nat.le_trans ih
      rw [Nat.pow_succ]
      exact Nat.le_trans (Nat.le_refl _) (by
        calc
          2^_ = 2^_*1 := (Nat.mul_one _).symm
          _ ≤ 2^_*2 := Nat.mul_le_mul_left _ (by decide))
  have ht : 2^s<B := Nat.lt_of_le_of_lt (hp s 31 hs) (by decide : 2^31<B)
  rw [← Bsq64]
  exact product64 x (2^s) carry hx ht hc

-- Human reading: old+B<2B and sub≤B. Both are far below B²=2^64.
theorem subtractionIntermediate64 (old sub : Nat) (ho : old<B) (hs : sub≤B) :
    old+B<2^64 ∧ sub<2^64 := by
  refine ⟨Nat.lt_of_lt_of_le (Nat.add_lt_add_right ho B) (by decide),?_⟩
  exact Nat.lt_of_le_of_lt hs (by decide)

-- Human reading: Apply the product64 theorem, then rewrite B²=2^64. This is the intermediate before the low/high split.
theorem productIntermediate64 (a d c : Nat) (ha : a<B) (hd : d<B) (hc : c<B) :
    a*d+c<2^64 := by rw [← Bsq64]; exact product64 a d c ha hd hc

-- Human reading: The add-back sum is less than 2B. Compare that explicit bound with 2^64.
theorem addBackIntermediate64 (x d c : Nat) (hx : x<B) (hd : d<B) (hc : c≤1) :
    x+d+c<2^64 := Nat.lt_trans (addSumBound x d c hx hd hc) (by decide)

/-- The test is reached only with rem<B, and one update adds at most B-1.
    This prevents constructing the conceptual three-word left/right products. -/
-- Human reading: Both rem and d are below B when the guard permits the update. The sum is below 2B and hence 2^64.
theorem correctionUpdate64 (rem d : Nat) (hr : rem<B) (hd : d<B) :
    rem+d<2*B ∧ rem+d<2^64 := by
  have h : rem+d<B+B := Nat.add_lt_add hr hd
  exact ⟨by simpa only [show 2*B=B+B by decide] using h,
    Nat.lt_trans h (by decide)⟩

-- Human reading: A product of two words is a special product-plus-zero. The right side is one pair of bounded words.
theorem correctionSides64 (a e rem u : Nat) (ha : a<B) (he : e<B) (hr : rem<B) (hu : u<B) :
    a*e<2^64 ∧ rem*B+u<2^64 := by
  exact ⟨by simpa only [Nat.add_zero] using productIntermediate64 a e 0 ha he Bpos,
    pair64 rem u hr hu⟩

/-- With the clipped estimate, the remainder is less than 2B even
    before the first guard (the unclipped case has remainder <d). -/
-- Alternative to sub_lt_iff_lt_add: use sub_add_cancel to introduce the tested
-- multiple, then cancel it from both sides of the strict inequality.
-- Human reading: If clipped, use H<Bd+B to bound H−(B−1)d below d+B<2B. Otherwise subtraction gives the ordinary division remainder.
theorem clippedRemBound (h d : Nat) (hd0 : 0<d) (hd : d<B)
    (hh : h<(B*d+B)) :
    h-estimate d h*d<2*B := by
  unfold estimate
  by_cases hclip : B-1≤h/d
  · rw [Nat.min_eq_left hclip]
    have hle : (B-1)*d≤h := (Nat.le_div_iff_mul_le hd0).1 hclip
    apply (Nat.sub_lt_iff_lt_add hle).2
    have he : B*d=(B-1)*d+d := by
      have hB : B-1+1=B := Nat.sub_add_cancel (by decide : 1≤B)
      calc
        B*d=(B-1+1)*d := congrArg (fun z => z*d) hB.symm
        _=(B-1)*d+d := by rw [Nat.add_mul,Nat.one_mul]
    calc
      h < B*d+B := hh
      _ = (B-1)*d+(d+B) := by rw [he]; ac_rfl
      _ ≤ (B-1)*d+2*B := Nat.add_le_add_left
          (by simpa only [show 2*B=B+B by decide] using Nat.add_le_add_right (Nat.le_of_lt hd) B) _
      _ = 2*B+(B-1)*d := Nat.add_comm _ _
  · rw [Nat.min_eq_right (Nat.le_of_not_ge hclip)]
    have hm := Nat.mod_add_div h d
    have he : h-(h/d)*d=h%d := by
      calc
        h-(h/d)*d = (h%d+d*(h/d))-(h/d)*d := congrArg (fun x => x-(h/d)*d) hm.symm
        _ = h%d := by rw [Nat.mul_comm d (h/d),Nat.add_sub_cancel]
    rw [he]
    exact Nat.lt_trans (Nat.mod_lt h hd0) (Nat.lt_trans hd (by decide))

/-- C's right shift always yields a bounded word because the lower
    part is < f and the high incoming remainder is < t. Its length is
    unchanged. This check also explains why conversion to uint32_t is exact. -/
-- Human reading: Since B=tf, the quotient of a low word by t is below f. Adding the next remainder multiple gives a word below tf and preserves length.
theorem rightShiftWordsOk (t f : Nat) (xs : List Nat) (ht : 0<t)
    (hbase : B=t*f) (hx : words xs) :
    words (rightShiftWords t f xs) ∧ (rightShiftWords t f xs).length=xs.length := by
  induction xs with
  | nil => exact ⟨True.intro,rfl⟩
  | cons x xs ih =>
    have hq : x/t<f := (Nat.div_lt_iff_lt_mul ht).2 (by
      simpa only [hbase,Nat.mul_comm] using hx.1)
    have hr : headWord xs%t<t := Nat.mod_lt _ ht
    have hb : x/t+(headWord xs%t)*f < B := by
      calc
        x/t+(headWord xs%t)*f < f+(headWord xs%t)*f := Nat.add_lt_add_right hq _
        _ = (headWord xs%t+1)*f := by rw [Nat.add_mul,Nat.one_mul,Nat.add_comm]
        _ ≤ t*f := Nat.mul_le_mul_right _ (Nat.succ_le_of_lt hr)
        _ = B := hbase.symm
    obtain ⟨hw,hl⟩ := ih hx.2
    exact ⟨⟨hb,hw⟩,congrArg Nat.succ hl⟩

/-- Trimming drops a zero suffix rather than changing digit order. Its
    auxiliary result is either empty or has nonzero most significant word. -/
-- Human reading: A zero with empty tail is discarded; a nonzero with empty tail establishes the top. A nonempty canonical tail remains the top after prefixing.
theorem trimAux_top (xs : List Nat) :
    trimAux xs=[] ∨ topNonzero (trimAux xs) := by
  induction xs with
  | nil => exact Or.inl rfl
  | cons x xs ih =>
    unfold trimAux
    cases h : trimAux xs with
    | nil =>
      by_cases hx : x=0
      · rw [if_pos hx]; exact Or.inl rfl
      · rw [if_neg hx]; exact Or.inr hx
    | cons y ys =>
      right
      have ht : topNonzero (y::ys) := by
        rcases ih with hzero|ht
        · rw [h] at hzero; cases hzero
        · simpa only [h] using ht
      exact ht

-- Human reading: The empty auxiliary is replaced by [0]. Otherwise the auxiliary top theorem guarantees the top is nonzero.
theorem trim_canonical (xs : List Nat) : trim xs=[0] ∨ topNonzero (trim xs) := by
  unfold trim
  cases h : trimAux xs with
  | nil => exact Or.inl rfl
  | cons y ys =>
    right
    rcases trimAux_top xs with hnil|ht
    · rw [h] at hnil; cases hnil
    · simpa only [h] using ht

/-- For C's while correction rem is a nonnegative integer; a estimate
    ≤ h/d, so its subtraction is exact in Nat and can be reconstructed
    by adding back the tested product. -/
-- Human reading: The estimate does not exceed h/d. Multiplying by the positive divisor permits exact subtraction and re-addition.
theorem estimateRemainderExact (h d : Nat) (hd : 0<d) :
    h=estimate d h*d+(h-estimate d h*d) :=
  splitSub _ _ ((Nat.le_div_iff_mul_le hd).1 (Nat.min_le_right _ _))

-- Closed small calculations. Two ordinary normalized cases have a true
-- borrow after next-word correction: W=D−1 and W=2D−1 at divisor length 3.
-- In each, the last word (not in the prefix test) is decisive.
example : divmod [0] [1]=([0],[0]) := by decide
example : divmod [9] [2]=([4],[1]) := by decide
example : divmod [0,1] [3]=([1431655765],[1]) := by decide
example : divmod [3] [4,1]=([0],[3]) := by decide
example : divmod [0,3] [0,1]=([3],[0]) := by decide
example : divmod [4294967295,4294967295] [4294967295,1]=([2147483648],[2147483647]) := by decide
example : divmod [4294967294,4294967295,2147483648] [4294967295,4294967295,2147483648]=
  ([0],[4294967294,4294967295,2147483648]) := by decide
example : divmod [4294967293,4294967295,1,1] [4294967295,4294967295,2147483648]=
  ([1],[4294967294,4294967295,2147483648]) := by decide

end Dot0257
