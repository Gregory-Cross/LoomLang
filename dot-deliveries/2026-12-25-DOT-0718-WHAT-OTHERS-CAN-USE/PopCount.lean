import Init
/- Source: pinned LoomLang 453d10caa73a59fa16b893730e28b30c877635e7; see extraction map.
Count/Mask.lean and Count/Fields.lean
Standalone mathematical port; original mathematical definitions/proofs retained. -/
namespace PackedCount
/-! One number as a row of bits: a block of `span` bits, repeated by doubling. No Loom here. -/

def Block (p span v:Nat) (f:Nat→Bool):Prop :=
  ∀ j, v.testBit j=(decide (j<span) && f (j%p))

theorem period_sub {p span j:Nat} (hp:p∣span) (hj:span≤j) : (j-span)%p=j%p := by
  have he:span+(j-span)=j:=by omega
  have hz:span%p=0:=Nat.mod_eq_zero_of_dvd hp
  have ht:=Nat.add_mod span (j-span) p
  rw [he,hz,Nat.zero_add,Nat.mod_mod] at ht
  exact ht.symm

theorem block_expand {p span v:Nat} {f:Nat→Bool} (hp:p∣span) (h:Block p span v f):
    Block p (span+span) (v|||(v<<<span)) f := by
  intro j
  rw [Nat.testBit_or,Nat.testBit_shiftLeft,h j,h (j-span)]
  by_cases hj:j<span
  · simp [hj,show ¬span≤j by omega,show j<span+span by omega]
  · have hge:span≤j:=by omega
    by_cases hh:j<span+span
    · have hsub:j-span<span:=by omega
      simp [hj,hge,hh,hsub,period_sub hp hge]
    · have hsub:¬j-span<span:=by omega
      simp [hj,hge,hh,hsub]

def repeatMask (v span N:Nat):Nat :=
  if 0<span ∧ span<N then repeatMask (v|||(v<<<span)) (span+span) N else v
termination_by N-span
decreasing_by omega

theorem repeated (p span N v:Nat) (f:Nat→Bool) (hs:0<span) (hp:p∣span)
    (h:Block p span v f): ∃ final, N≤final ∧ p∣final ∧ Block p final (repeatMask v span N) f := by
  rw [repeatMask]
  by_cases hh:span<N
  · rw [ite_eq_left ⟨hs,hh⟩]
    exact repeated p (span+span) N _ f (by omega) (Nat.dvd_add hp hp) (block_expand hp h)
  · exact ⟨span,by omega,hp,by simpa [hh] using h⟩
termination_by N-span
decreasing_by omega

theorem repeated_bits (p span N v:Nat) (f:Nat→Bool) (hs:0<span) (hp:p∣span)
    (h:Block p span v f) (j:Nat) (hj:j<N) :
    (repeatMask v span N).testBit j=f (j%p) := by
  obtain ⟨final,hN,_,hb⟩:=repeated p span N v f hs hp h
  rw [hb j]; simp [show j<final by omega]

theorem seed_multiple (p:Nat) (hp:0<p):Block p p 1 (fun r=>decide (r=0)) := by
  intro j
  change (2^0).testBit j=_
  rw [Nat.testBit_two_pow]
  by_cases hj:j<p
  · simp [hj,Nat.mod_eq_of_lt hj,eq_comm]
  · have hz:0≠j:=by omega
    simp [hj,hz]

theorem multiple_bits (p N j:Nat) (hp:0<p) (hj:j<N):
    (repeatMask 1 p N).testBit j=decide (j%p=0) :=
  repeated_bits p p N 1 _ hp (Nat.dvd_refl _) (seed_multiple p hp) j hj

theorem seed_low (h:Nat) (hh:0<h):Block (h+h) (h+h) (2^h-1) (fun r=>decide (r<h)) := by
  intro j
  rw [Nat.testBit_two_pow_sub_one]
  by_cases hj:j<h+h
  · simp [hj,Nat.mod_eq_of_lt hj]
  · simp [hj,show ¬j<h by omega]

end PackedCount
namespace PackedCount
/-! Counting the ones of a number by adding neighbouring fields, whose width doubles. No Loom here. -/

def fold (z h N:Nat):Nat :=
 if 0<h ∧ h<N then
   let low:=repeatMask (2^h-1) (h+h) N
   fold ((z&&&low)+((z>>>h)&&&low)) (h+h) N
 else z
termination_by N-h
decreasing_by omega

def bitCount : Nat → Nat → Nat
  | 0,_ => 0
  | n+1,z => bitCount n z + if z.testBit n then 1 else 0

def pack (h : Nat) : List Nat → Nat
  | [] => 0
  | a::l => a + 2^h*pack h l

def evens : List Nat → List Nat
  | [] => []
  | [a] => [a]
  | a::_::xs => a::evens xs

def pairSums : List Nat → List Nat
  | [] => []
  | [a] => [a]
  | a::b::xs => (a+b)::pairSums xs

def Bounded (h : Nat) (xs : List Nat) : Prop := ∀ x, x∈xs → x < 2^h

def Counts (h : Nat) (xs : List Nat) : Prop := ∀ x, x∈xs → x≤h

def MaskPrefix (h m l : Nat) : Prop :=
  ∀ k, k<h*l → m.testBit k = decide (k%(h+h)<h)

theorem pack_pair (h a b : Nat) (xs : List Nat) :
    pack h (a::b::xs) = (2^(h+h)*pack h xs)+(2^h*b+a) := by
  simp only [pack,Nat.pow_add,Nat.mul_add,Nat.mul_assoc]
  omega

theorem low_pair_lt {h a b : Nat} (ha : a<2^h) (hb : b<2^h) :
    2^h*b+a<2^(h+h) := by
  rw [Nat.pow_add]
  have hm := Nat.mul_le_mul_left (2^h) (show b+1≤2^h by omega)
  rw [Nat.mul_succ] at hm
  omega

theorem and_split (s x a m : Nat) (ha : a<2^s) :
    (2^s*x+a) &&& m = 2^s*(x&&&(m>>>s)) + (a&&&m) := by
  have hlow : a&&&m<2^s := Nat.lt_of_le_of_lt Nat.and_le_left ha
  apply Nat.eq_of_testBit_eq
  intro k
  rw [Nat.testBit_and,Nat.testBit_two_pow_mul_add _ ha,
    Nat.testBit_two_pow_mul_add _ hlow]
  by_cases hk:k<s
  · simp [hk,Nat.testBit_and]
  · have hge : s≤k := by omega
    simp only [hk,ite_false,Nat.testBit_and,Nat.testBit_shiftRight]
    congr 1
    congr 1
    omega

theorem low_one (h a m : Nat) (ha : a<2^h) (hm : MaskPrefix h m 1) :
    a&&&m=a := by
  apply Nat.eq_of_testBit_eq
  intro k
  rw [Nat.testBit_and]
  by_cases hk:k<h
  · have hk2 : k<h+h := by omega
    rw [hm k (by simpa using hk)]
    simp [Nat.mod_eq_of_lt hk2,hk]
  · have haz : a.testBit k=false :=
      Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le ha
        (Nat.pow_le_pow_right (by decide) (by omega)))
    simp [haz]

theorem low_pair (h a b m : Nat) (ha : a<2^h) (hb : b<2^h)
    (hm : MaskPrefix h m 2) :
    (2^h*b+a)&&&m=a := by
  apply Nat.eq_of_testBit_eq
  intro k
  rw [Nat.testBit_and,Nat.testBit_two_pow_mul_add _ ha]
  by_cases hk:k<h
  · have hk2 : k<h+h := by omega
    rw [hm k (by omega)]
    simp [Nat.mod_eq_of_lt hk2,hk]
  · have haz : a.testBit k=false :=
      Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le ha
        (Nat.pow_le_pow_right (by decide) (by omega)))
    by_cases hk2:k<h+h
    · rw [hm k (by omega)]
      simp [Nat.mod_eq_of_lt hk2,hk,haz]
    · have hbz : b.testBit (k-h)=false :=
        Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le hb
          (Nat.pow_le_pow_right (by decide) (by omega)))
      simp [hk,haz,hbz]

theorem prefix_shorter {h m l j : Nat} (hm : MaskPrefix h m l) (hj : j≤l) :
    MaskPrefix h m j := by
  intro k hk
  exact hm k (Nat.lt_of_lt_of_le hk (Nat.mul_le_mul_left h hj))

theorem prefix_shift (h m l : Nat) (hm : MaskPrefix h m (l+2)) :
    MaskPrefix h (m>>>(h+h)) l := by
  intro k hk
  rw [Nat.testBit_shiftRight]
  have ht : h+h+k<h*(l+2) := by
    rw [Nat.mul_add,Nat.mul_two]
    omega
  rw [hm _ ht, Nat.add_mod]
  simp

theorem even_mask (h m : Nat) (xs : List Nat)
    (hb : Bounded h xs) (hm : MaskPrefix h m xs.length) :
    pack h xs &&& m = pack (h+h) (evens xs) := by
  match xs with
  | [] => simp [pack,evens]
  | [a] =>
      have ha := hb a (by simp)
      have hm1 : MaskPrefix h m 1 := by simpa using hm
      simpa [pack,evens] using low_one h a m ha hm1
  | a::b::xs =>
      have ha := hb a (by simp)
      have hbb := hb b (by simp)
      have hrest : Bounded h xs := fun x hx => hb x (by simp [hx])
      have hms : MaskPrefix h (m>>>(h+h)) xs.length := by
        apply prefix_shift
        simpa [List.length_cons, Nat.add_assoc] using hm
      have hm2 : MaskPrefix h m 2 := prefix_shorter hm (by simp)
      rw [pack_pair, and_split _ _ _ _ (low_pair_lt ha hbb),
        low_pair h a b m ha hbb hm2,
        even_mask h (m>>>(h+h)) xs hrest hms]
      simp only [evens,pack]
      omega
termination_by xs.length

theorem shift_pack (h : Nat) (xs : List Nat) (hb : Bounded h xs) :
    pack h xs>>>h = pack h xs.tail := by
  cases xs with
  | nil => simp [pack]
  | cons a xs =>
      have ha := hb a (by simp)
      simp only [pack,List.tail_cons,Nat.shiftRight_eq_div_pow]
      rw [Nat.add_comm, Nat.mul_add_div (Nat.two_pow_pos _), Nat.div_eq_of_lt ha, Nat.add_zero]

theorem evens_cons (a : Nat) (xs : List Nat) : evens (a::xs)=a::evens xs.tail := by
  cases xs <;> rfl

theorem pack_pair_sum (h : Nat) (xs : List Nat) :
    pack (h+h) (evens xs) + pack (h+h) (evens xs.tail) =
      pack (h+h) (pairSums xs) := by
  match xs with
  | [] => simp [pack,evens,pairSums]
  | [a] => simp [pack,evens,pairSums]
  | a::b::xs =>
      simp only [List.tail_cons,evens,pairSums,pack]
      rw [evens_cons b xs]
      simp only [pack]
      calc
        _ = a+b + 2^(h+h)*(pack (h+h) (evens xs)+pack (h+h) (evens xs.tail)) := by
              rw [Nat.mul_add]; omega
        _ = _ := by rw [pack_pair_sum h xs]
termination_by xs.length

theorem pair_stage (h m : Nat) (xs : List Nat)
    (hb : Bounded h xs) (hm : MaskPrefix h m xs.length) :
    (pack h xs &&& m)+((pack h xs>>>h)&&& m) = pack (h+h) (pairSums xs) := by
  rw [even_mask h m xs hb hm,shift_pack h xs hb]
  have ht : Bounded h xs.tail := fun x hx => hb x (List.mem_of_mem_tail hx)
  have hm' : MaskPrefix h m xs.tail.length := prefix_shorter hm (by cases xs <;> simp)
  rw [even_mask h m xs.tail ht hm',pack_pair_sum]

def ExactLen (h n l : Nat) : Prop :=
  n≤h*l ∧ ∀ i, i<l → h*i<n

theorem pair_length (xs : List Nat) :
    2*(pairSums xs).length=xs.length ∨ 2*(pairSums xs).length=xs.length+1 := by
  match xs with
  | [] => simp [pairSums]
  | [a] => simp [pairSums]
  | a::b::xs =>
      have h := pair_length xs
      simp only [pairSums,List.length_cons]
      rcases h with h|h
      · left; omega
      · right; omega
termination_by xs.length

theorem pair_exactLen {h n : Nat} (xs : List Nat) (he : ExactLen h n xs.length) :
    ExactLen (h+h) n (pairSums xs).length := by
  have hx := pair_length xs
  have hle : xs.length≤2*(pairSums xs).length := by rcases hx <;> omega
  constructor
  · have hm := Nat.mul_le_mul_left h hle
    have hid : h*(2*(pairSums xs).length) = (h+h)*(pairSums xs).length := by
      rw [←Nat.mul_assoc,Nat.mul_two]
    rw [hid] at hm
    exact Nat.le_trans he.1 hm
  · intro i hi
    have hix : 2*i<xs.length := by rcases hx <;> omega
    have hm := he.2 (2*i) hix
    rwa [←Nat.mul_assoc,Nat.mul_two] at hm

theorem pair_counts (h : Nat) (xs : List Nat) (hc : Counts h xs) :
    Counts (h+h) (pairSums xs) := by
  match xs with
  | [] => simp [Counts,pairSums]
  | [a] =>
      intro x hx
      have ha := hc a (by simp)
      simp [pairSums] at hx
      omega
  | a::b::xs =>
      have hr : Counts h xs := fun x hx => hc x (by simp [hx])
      have ha := hc a (by simp)
      have hb := hc b (by simp)
      intro x hx
      simp only [pairSums,List.mem_cons] at hx
      rcases hx with he|ht
      · omega
      · exact pair_counts h xs hr x ht
termination_by xs.length

theorem pair_sum (xs : List Nat) : (pairSums xs).sum=xs.sum := by
  match xs with
  | [] => rfl
  | [a] => rfl
  | a::b::xs =>
      simp only [pairSums,List.sum_cons,pair_sum xs]
      omega
termination_by xs.length

theorem counts_bounded {h : Nat} {xs : List Nat} (hc : Counts h xs) :
    Bounded h xs := fun x hx => Nat.lt_of_le_of_lt (hc x hx) Nat.lt_two_pow_self

theorem prefix_for_lanes {h n l : Nat} (hh:0<h) (he:ExactLen h n l) :
    MaskPrefix h (repeatMask (2^h-1) (h+h) n) l := by
  obtain ⟨span,hspan,hd,hb⟩ := repeated (h+h) (h+h) n
    (2^h-1) (fun r => decide (r<h)) (by omega) (Nat.dvd_refl _)
    (seed_low h hh)
  obtain ⟨q,hq⟩ := hd
  have hspanEq : span=h*(q+q) := by rw [hq,Nat.add_mul,Nat.mul_add]
  have hlen : l≤q+q := by
    by_cases hl : l≤q+q
    · exact hl
    · have hx := he.2 (q+q) (by omega)
      omega
  have hcover : h*l≤span := by
    rw [hspanEq]
    exact Nat.mul_le_mul_left h hlen
  intro k hk
  rw [hb k]
  simp [show k<span by omega]

theorem fold_pack (n h : Nat) (xs : List Nat) (hh:0<h)
    (hc : Counts h xs) (he : ExactLen h n xs.length) :
    fold (pack h xs) h n = xs.sum := by
  rw [fold]
  by_cases hhn:h<n
  · rw [ite_eq_left ⟨hh,hhn⟩]
    have hp := prefix_for_lanes hh he
    dsimp only
    rw [pair_stage h _ xs (counts_bounded hc) hp]
    rw [fold_pack n (h+h) (pairSums xs) (by omega)
       (pair_counts h xs hc) (pair_exactLen xs he), pair_sum]
  · rw [ite_eq_right (by intro h; exact hhn h.2)]
    have hl : xs.length≤1 := by
      by_cases hxl:xs.length≤1
      · exact hxl
      · have hi := he.2 1 (by omega)
        rw [Nat.mul_one] at hi
        omega
    cases xs with
    | nil => rfl
    | cons a xs =>
        cases xs with
        | nil => simp [pack]
        | cons b xs => simp at hl
termination_by n-h
decreasing_by omega

def bits : Nat → Nat → List Nat
  | 0,_ => []
  | n+1,z => (z%2)::bits n (z/2)

theorem bits_length (n z : Nat) : (bits n z).length=n := by
  induction n generalizing z with
  | zero => rfl
  | succ n ih => simp [bits,ih]

theorem bits_counts (n z : Nat) : Counts 1 (bits n z) := by
  induction n generalizing z with
  | zero => simp [Counts,bits]
  | succ n ih =>
      intro x hx
      simp only [bits,List.mem_cons] at hx
      rcases hx with he|ht
      · have hm := Nat.mod_lt z (by decide : 0<2)
        omega
      · exact ih (z/2) x ht

theorem pack_bits (n z : Nat) (hz : z<2^n) : pack 1 (bits n z)=z := by
  induction n generalizing z with
  | zero => simp at hz; simp [pack,bits,hz]
  | succ n ih =>
      have hd : z/2<2^n := by
        rw [Nat.div_lt_iff_lt_mul (by decide)]
        simpa [Nat.pow_succ] using hz
      simp only [bits,pack,show 2^1=2 by decide,ih _ hd]
      have hm := Nat.div_add_mod z 2
      omega

theorem low_bit_count (n z : Nat) : bitCount (n+1) z =
    (if z.testBit 0 then 1 else 0)+bitCount n (z>>>1) := by
  induction n with
  | zero => simp [bitCount]
  | succ n ih =>
      simp only [bitCount]
      rw [show bitCount n z + (if z.testBit n then 1 else 0)
        = (if z.testBit 0 then 1 else 0)+bitCount n (z>>>1) by
          exact ih]
      rw [Nat.testBit_shiftRight]
      rw [Nat.add_comm 1 n]
      omega

theorem bits_sum (n z : Nat) : (bits n z).sum=bitCount n z := by
  induction n generalizing z with
  | zero => rfl
  | succ n ih =>
      simp only [bits,List.sum_cons,ih]
      rw [low_bit_count,Nat.testBit_zero,Nat.shiftRight_eq_div_pow]
      simp only [decide_eq_true_eq,Nat.pow_one]
      have hm := Nat.mod_lt z (by decide : 0<2)
      split <;> omega

theorem fold_correct (n z : Nat) (hz:z<2^n) :
    fold z 1 n = bitCount n z := by
  have he : ExactLen 1 n (bits n z).length := by
    rw [bits_length]
    simp [ExactLen]
  rw [← pack_bits n z hz,fold_pack n 1 (bits n z) (by decide)
    (bits_counts n z) he,bits_sum]
  rw [pack_bits n z hz]

end PackedCount

example : PackedCount.fold 37 1 6 = 3 := by rw [PackedCount.fold_correct 6 37 (by decide)]; decide
#print axioms PackedCount.fold_correct
#print axioms PackedCount.repeated_bits
