import Buffer
namespace Digit
namespace CountedDivision

-- One visit per slot. Initialization and remainder scanning use the same
-- counted copy; padding is explicit and does not add a second traversal.
def load : Nat → List Bool → List Bool × Nat
  | 0,_ => ([],0)
  | n+1,[] => let r := load n []; (false::r.1,r.2+1)
  | n+1,b::bs => let r := load n bs; (b::r.1,r.2+1)
theorem load_len (n : Nat) (xs : List Bool) : (load n xs).1.length=n ∧ (load n xs).2=n := by
  induction n generalizing xs with
  | zero => simp [load]
  | succ n ih => cases xs <;> simp [load, (ih _).1, (ih _).2]

theorem load_val (n : Nat) (xs : List Bool) (h : xs.length ≤ n) : value (load n xs).1 = value xs := by
  induction n generalizing xs with
  | zero => cases xs with | nil => rfl | cons x xs => simp at h
  | succ n ih =>
    cases xs with
    | nil => simp [load,value,bit,ih [] (by simp)]
    | cons b bs => simp [load,value,ih bs (by simpa using h)]

-- Descend through all B positions, reading the old predecessor at each
-- visit. The list is little endian; the consumed predecessor is carried
-- as an input, not an extra traversal. This is a functional state model.
def shiftSlots : List Bool → Bool → List Bool × Nat
  | [],_ => ([],0)
  | x::xs,b => let r := shiftSlots xs x; (b::r.1,r.2+1)
theorem shift_len (xs : List Bool) (b : Bool) : (shiftSlots xs b).1.length=xs.length ∧ (shiftSlots xs b).2=xs.length := by
  induction xs generalizing b with
  | nil => simp [shiftSlots]
  | cons x xs ih => simp [shiftSlots,(ih x).1,(ih x).2]

theorem shift_val (xs : List Bool) (b : Bool) (h : 2*value xs+bit b < 2^xs.length) :
    value (shiftSlots xs b).1 = 2*value xs+bit b := by
  induction xs generalizing b with
  | nil => cases b <;> simp [value,shiftSlots,bit] at h ⊢
  | cons x xs ih =>
    have hh : 2*value xs+bit x < 2^xs.length := by
      simp only [value,List.length_cons,Nat.pow_succ] at h
      have hb := bit_lt b; omega
    simp [shiftSlots,value,ih x hh]; omega

-- Compare high first, but visit every position even after disagreement.
def compareSlots : List Bool → List Bool → Ordering × Nat
  | x::xs,y::ys =>
    let r := compareSlots xs ys
    let c := match r.1 with
      | .eq => if x=y then .eq else if x then .gt else .lt
      | .gt => .gt
      | .lt => .lt
    (c,r.2+1)
  | _,_ => (.eq,0)
theorem compare_slots (xs ys : List Bool) (h : xs.length=ys.length) :
    (compareSlots xs ys).1=cmp xs ys ∧ (compareSlots xs ys).2=xs.length := by
  induction xs generalizing ys with
  | nil => cases ys <;> simp [compareSlots,cmp] at *
  | cons x xs ih =>
    cases ys with
    | nil => simp at h
    | cons y ys =>
      have ht : xs.length=ys.length := by simpa using h
      simp [compareSlots,cmp,(ih ys ht).1,(ih ys ht).2] <;> rfl

-- Subtraction ascends from low digit with borrow.
def subSlots : List Bool → List Bool → Bool → (List Bool × Bool) × Nat
  | x::xs,y::ys,b =>
    let d := subDigit x y b
    let r := subSlots xs ys d.2
    ((d.1::r.1.1,r.1.2),r.2+1)
  | _,_,b => (([],b),0)
theorem sub_slots (xs ys : List Bool) (b : Bool) (h : xs.length=ys.length) :
    (subSlots xs ys b).1 = subtract xs ys b ∧ (subSlots xs ys b).2=xs.length := by
  induction xs generalizing ys b with
  | nil => cases ys <;> simp [subSlots,subtract] at *
  | cons x xs ih =>
    cases ys with
    | nil => simp at h
    | cons y ys =>
      have ht : xs.length=ys.length := by simpa using h
      simp [subSlots,subtract,(ih ys _ ht).1,(ih ys _ ht).2]

-- One quotient decision is counted after the optional subtraction.
def roundSlots (s ds : List Bool) (b : Bool) : (Bool × List Bool) × Nat :=
  let z := shiftSlots s b
  let c := compareSlots z.1 ds
  if c.1 = .lt then ((false,z.1),z.2+c.2+1)
  else let t := subSlots z.1 ds false; ((true,t.1.1),z.2+c.2+t.2+1)

theorem round_slots (s ds : List Bool) (b : Bool) (hl : s.length=ds.length)
    (hz : 2*value s+bit b < 2^s.length) :
    let r := roundSlots s ds b
    (r.1.1,value r.1.2)=step (value s) (value ds) b ∧
    r.1.2.length=s.length ∧ r.2=2*s.length+1+s.length*bit r.1.1 := by
  have hlen : (shiftSlots s b).1.length=ds.length := by rw [(shift_len s b).1,hl]
  have cmpE := compare_slots (shiftSlots s b).1 ds hlen
  have subE := sub_slots (shiftSlots s b).1 ds false hlen
  have hv := shift_val s b hz
  have cmpV := (compare_fixed (shiftSlots s b).1 ds hlen).1
  by_cases h : cmp (shiftSlots s b).1 ds = .lt
  · have hvlt := cmpV.mp h
    simp only [roundSlots,cmpE.1,h,if_true,step,hv,show ¬ value ds ≤ 2*value s+bit b by omega,if_false,Prod.fst,Prod.snd]
    rw [(shift_len s b).1,(shift_len s b).2,cmpE.2,(shift_len s b).1]
    simp [bit]; omega
  · have hge : value ds ≤ value (shiftSlots s b).1 := by
      have hnot : ¬value (shiftSlots s b).1 < value ds := fun hh => h (cmpV.mpr hh); omega
    have subV := (no_final_borrow _ _ hlen hge).2
    simp only [roundSlots,cmpE.1,h,if_false,subE.1,step,show value ds ≤ 2*value s+bit b by omega,if_true,Prod.fst,Prod.snd]
    rw [subV,hv,subtract_length _ _ false hlen,(shift_len s b).1,(shift_len s b).2,cmpE.2,subE.2,(shift_len s b).1]
    simp [bit]; omega

-- Process high quotient positions first, descending through the input suffix.
def rounds (ds s : List Bool) : List Bool → (List Bool × List Bool) × Nat
  | [] => (([],s),0)
  | b::bs =>
    let r := rounds ds s bs
    let t := roundSlots r.1.2 ds b
    ((t.1.1::r.1.1,t.1.2),r.2+t.2)

theorem rounds_correct (ds s xs : List Bool) (hl : s.length=ds.length)
    (hd : 2*value ds ≤ 2^s.length) (hs : value s < value ds) :
    let r := rounds ds s xs
    (r.1.1,value r.1.2)=restore (value ds) (value s) xs ∧
    r.1.2.length=s.length ∧
    r.2=xs.length*(2*s.length+1)+s.length*ones r.1.1 := by
  induction xs with
  | nil => simp [rounds,restore,ones]
  | cons b bs ih =>
    have he := congrArg Prod.fst ih.1
    have hv := congrArg Prod.snd ih.1
    have inv := (restore_inv (value ds) (value s) bs hs).2
    change value (rounds ds s bs).1.2 = _ at hv
    change (rounds ds s bs).1.1 = _ at he
    have hlen := ih.2.1
    have hb := bit_lt b
    have hz : 2*value (rounds ds s bs).1.2+bit b < 2^(rounds ds s bs).1.2.length := by
      rw [hlen,hv]; omega
    have hround := round_slots (rounds ds s bs).1.2 ds b (by rw [hlen,hl]) hz
    have ht := congrArg Prod.fst hround.1
    have hr := congrArg Prod.snd hround.1
    change (roundSlots (rounds ds s bs).1.2 ds b).1.1 = _ at ht
    change value (roundSlots (rounds ds s bs).1.2 ds b).1.2 = _ at hr
    simp only [rounds,restore,Prod.fst,Prod.snd,List.length_cons,ones]
    constructor
    · rw [he,ht,hr,hv]
    · constructor
      · exact Eq.trans hround.2.1 hlen
      · rw [hround.2.2,ih.2.2,hlen]
        simp only [Nat.succ_eq_add_one,Nat.add_mul,Nat.mul_add,Nat.one_mul]
        ac_rfl

-- Separate successive digit visits for the last b remainder positions.
-- load may truncate its argument; below is its precise low-bit meaning.
theorem load_low (n : Nat) (xs : List Bool) :
    value (load n xs).1 = value (xs.take n) := by
  induction n generalizing xs with
  | zero => rfl
  | succ n ih =>
    cases xs with
    | nil => simp [load,value,bit,ih []]
    | cons b bs => simp [load,List.take,value,ih bs]

theorem load_fit (n : Nat) (xs : List Bool) (h : value xs < 2^n) :
    value (load n xs).1 = value xs := by
  rw [load_low]
  have hv := value_append (xs.take n) (xs.drop n)
  rw [List.take_append_drop,take_len] at hv
  by_cases hl : n ≤ xs.length
  · rw [Nat.min_eq_left hl] at hv
    cases hd : value (xs.drop n) with
    | zero => simp [hd] at hv; omega
    | succ v =>
      have hh : 2^n ≤ value xs := by
        rw [hv,hd,Nat.mul_succ]
        exact Nat.le_trans (Nat.le_add_left _ _) (Nat.le_add_left _ _)
      exact False.elim (Nat.not_lt_of_ge hh h)
  · rw [show xs.drop n=[] by apply List.drop_eq_nil_of_le; omega] at hv
    simp [value] at hv; exact hv.symm
 
-- pass follows C lines 101–131. Padding of the read-only divisor is a
-- representation view, not a claim of a second allocated B-bit array.
def runPass (x y : List Bool) : (List Bool × List Bool) × Nat :=
  let B := y.length+1
  let K := lowCount x.length y.length
  let initial := load B (x.drop K)
  let ds := (load B y).1
  let qr := rounds ds initial.1 (x.take K)
  let r := load y.length qr.1.2
  ((qr.1.1,r.1),initial.2+qr.2+r.2)

theorem pass_correct (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length ≤ x.length) :
    let r := runPass x y
    (r.1.1,value r.1.2)=divPass x y ∧
    r.2=(y.length+1)+(x.length-y.length+1)*(2*(y.length+1)+1)
        +(y.length+1)*ones r.1.1+y.length := by
  let B := y.length+1
  let K := lowCount x.length y.length
  let s := (load B (x.drop K)).1
  let ds := (load B y).1
  have hslen : s.length=B := (load_len _ _).1
  have hdlen : ds.length=B := (load_len _ _).1
  have hK := (long_width x y hy hd hab).1
  have hsl : (x.drop K).length ≤ B := by
    rw [List.length_drop]; dsimp [K,B,lowCount]; omega
  have hsv : value s = value (x.drop K) := load_val B _ hsl
  have hdv : value ds = value y := load_val B _ (by dsimp [B]; omega)
  have hh : value s < value ds := by rw [hsv,hdv]; exact (long_width x y hy hd hab).2
  have hpow : 2*value ds ≤ 2^s.length := by
    rw [hdv,hslen]; dsimp [B]; rw [Nat.pow_succ]; have h := value_lt y; omega
  have h := rounds_correct ds s (x.take K) (by rw [hslen,hdlen]) hpow hh
  simp only [hsv,hdv] at h
  have hr := congrArg Prod.snd h.1
  change value (rounds ds s (x.take K)).1.2 = _ at hr
  have hfit : value (rounds ds s (x.take K)).1.2 < 2^y.length := by
    rw [hr]
    have hv := (divPass_eq x y hy hd hab).2
    have hlt := value_lt y
    exact Nat.lt_trans hv hlt
  have he := congrArg Prod.fst h.1
  change (rounds ds s (x.take K)).1.1 = _ at he
  change ((rounds ds s (x.take K)).1.1,value (load y.length (rounds ds s (x.take K)).1.2).1)=divPass x y ∧ _
  constructor
  · rw [load_fit _ _ hfit,he,hr]
    rfl
  · change (load B (x.drop K)).2 + (rounds ds s (x.take K)).2 +
      (load y.length (rounds ds s (x.take K)).1.2).2 = _
    rw [(load_len _ _).2,h.2.2,(load_len _ _).2,hslen,take_len,Nat.min_eq_left hK]
    change B + (K * (2 * B + 1) + B * ones (rounds ds s (x.take K)).1.1) + y.length = B + K * (2 * B + 1) + B * ones (rounds ds s (x.take K)).1.1 + y.length
    omega

-- Two calls are explicit. First sizes outputs; second supplies their
-- contents. In this pure model both passes return the bit vectors.
def longRun (x y : List Bool) : (List Bool × List Bool) × Nat :=
  let size := runPass x y
  let emit := runPass x y
  ((canon emit.1.1,canon emit.1.2),size.2+emit.2+3)

def priceLong (a b : Nat) : Nat := 2*(b+1)+2*(a-b+1)*(3*(b+1)+1)+2*b+3

theorem long_result (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length≤x.length) :
    (longRun x y).1=divmod x y := by
  have h := (pass_correct x y hy hd hab).1
  have hq := congrArg Prod.fst h
  have hr := congrArg Prod.snd h
  have hlt := Nat.lt_trans (divPass_eq x y hy hd hab).2 (value_lt y)
  unfold longRun divmod
  simp only [show value y≠0 by omega,show ¬x.length<y.length by omega,decide_False,Bool.false_or,if_false]
  rw [hq]
  congr 1
  apply canonical_inj (canon_normal _) (canon_normal _)
  rw [canon_value,canon_value,emit_val _ _ hlt]
  exact hr

theorem long_count (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length≤x.length) :
    (longRun x y).2 = actualLongCount (y.length+1) y.length (divPass x y).1 := by
  have h := pass_correct x y hy hd hab
  have hl : (divPass x y).1.length=x.length-y.length+1 := by
    unfold divPass
    rw [restore_len,take_len,Nat.min_eq_left (long_width x y hy hd hab).1]
    rfl
  have hq := congrArg Prod.fst h.1
  simp only [longRun,Prod.snd,h.2,actualLongCount,hl]
  change (runPass x y).1.1 = (divPass x y).1 at hq
  rw [hq]
  omega

theorem long_price (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length≤x.length) :
    (longRun x y).2 ≤ priceLong x.length y.length := by
  rw [long_count x y hy hd hab]
  exact actual_long_price x y hy hd hab

-- Short positive division is a copy and four output/tuple actions;
-- zero is the identity-selected abstract reference route, NOT C copying.
def priceShort (a : Nat) := 2*(a+4)
def shortRun (x : List Bool) : (List Bool × List Bool) × Nat :=
  let r := load x.length x
  (([false],r.1),r.2+4)
def zeroRun (x : List Bool) : (List Bool × List Bool) × Nat := (([false],x),1)
theorem load_exact (xs : List Bool) : (load xs.length xs).1=xs := by
  induction xs with
  | nil => rfl
  | cons b bs ih => simp [load,ih]
theorem short_route (x y : List Bool) (hd : value y>0) (hab : x.length<y.length) :
    (shortRun x).1=divmod x y ∧ (shortRun x).2=x.length+4 ∧ (shortRun x).2≤priceShort x.length := by
  simp [shortRun,divmod,show value y≠0 by omega,hab,load_exact,(load_len _ _).2,priceShort]
  omega
theorem zero_route (x y : List Bool) (hz : value y=0) :
    (zeroRun x).1=divmod x y ∧ (zeroRun x).2=1 := by
  simp [zeroRun,divmod,hz]
-- Exact price slack: precisely one B-slot subtraction sweep per zero
-- quotient decision per pass. The equality is about grouped visits, not
-- CPU instruction counts.
theorem long_slack (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length≤x.length) :
    (longRun x y).2 + 2*(y.length+1)*((divPass x y).1.length-ones (divPass x y).1)
    = priceLong x.length y.length := by
  rw [long_count x y hy hd hab]
  have hl : (divPass x y).1.length=x.length-y.length+1 := by
    unfold divPass
    rw [restore_len,take_len,Nat.min_eq_left (long_width x y hy hd hab).1]
    rfl
  have ho := ones_le (divPass x y).1
  let B := y.length+1
  let K := (divPass x y).1.length
  let o := ones (divPass x y).1
  change 2*(B+K*(2*B+1)+B*o+y.length)+3+2*B*(K-o)=_
  have hk : o+(K-o)=K := by dsimp [K,o]; omega
  have hm := congrArg (fun t => 2*B*t) hk
  change 2*B*(o+(K-o))=2*B*K at hm
  rw [Nat.mul_add] at hm
  have hprice : priceLong x.length y.length = 2*B+2*K*(2*B+1)+2*B*K+2*y.length+3 := by
    unfold priceLong
    rw [←hl]
    change 2*B+2*K*(3*B+1)+2*y.length+3 = _
    have he : 2*K*(3*B+1)=2*K*(2*B+1)+2*B*K := by
      calc
        2*K*(3*B+1)=2*K*((2*B+1)+B) := by rw [show (3*B+1)=(2*B+1)+B by omega]
        _ = 2*K*(2*B+1)+2*B*K := by rw [Nat.mul_add]; congr 1; ac_rfl
    rw [he]; omega
  rw [hprice]
  have hleft : 2*(B+K*(2*B+1)+B*o+y.length) =
      2*B+2*K*(2*B+1)+2*B*o+2*y.length := by
    calc
      _ = 2*B+2*(K*(2*B+1))+2*(B*o)+2*y.length := by simp only [Nat.mul_add]
      _ = _ := by rw [show 2*(K*(2*B+1))=2*K*(2*B+1) by ac_rfl,show 2*(B*o)=2*B*o by ac_rfl]
  rw [hleft]
  omega

theorem long_tight (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length≤x.length)
    (ho : ones (divPass x y).1=(divPass x y).1.length) :
    (longRun x y).2=priceLong x.length y.length := by
  have h := long_slack x y hy hd hab
  rw [ho,Nat.sub_self,Nat.mul_zero,Nat.add_zero] at h
  exact h

-- Every recursive-prefix remainder is one B-bit buffer; its next shift
-- fits B and the subtraction output stays B. This proves logical slot
-- room for the functional state, not simultaneously live Lean lists.
theorem prefix_room (ds s xs : List Bool) (hl : s.length=ds.length)
    (hd : 2*value ds ≤ 2^s.length) (hs : value s < value ds) :
    (rounds ds s xs).1.2.length=s.length ∧
    value (rounds ds s xs).1.2 < value ds := by
  have h := rounds_correct ds s xs hl hd hs
  have hv := congrArg Prod.snd h.1
  exact ⟨h.2.1,by rw [show value (rounds ds s xs).1.2 = _ from hv]; exact (restore_inv _ _ _ hs).2⟩

theorem output_room (x y : List Bool) (hx : Canonical x) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length≤x.length) :
    (longRun x y).1.1.length + (longRun x y).1.2.length + 3 ≤ x.length+4 := by
  have h := division_room x y hx hy
  rw [long_result x y hy hd hab]
  have hb := canonical_minwidth hy
  have hK : 1 ≤ x.length-y.length+1 := by omega
  have hymax : max 1 y.length = y.length := Nat.max_eq_right hb
  rw [Nat.max_eq_right hK] at h
  simp only [show ¬value y=0 by omega,if_false,Nat.min_eq_right hab,hymax] at h
  omega

-- A mutation refusing the equality case fails for a one-bit 1 / 1 round.
def wrongEqualStep (s d : Nat) (b : Bool) : Bool × Nat :=
  let z := 2*s+bit b
  if d < z then (true,z-d) else (false,z)
theorem wrong_equal_control : wrongEqualStep 0 1 true ≠ step 0 1 true := by decide
end CountedDivision
end Digit
#print axioms Digit.CountedDivision.round_slots
#print axioms Digit.CountedDivision.rounds_correct
#print axioms Digit.CountedDivision.pass_correct
#print axioms Digit.CountedDivision.long_result
#print axioms Digit.CountedDivision.long_price
#print axioms Digit.CountedDivision.long_tight
#print axioms Digit.CountedDivision.prefix_room
#print axioms Digit.CountedDivision.output_room
#print axioms Digit.CountedDivision.short_route
#print axioms Digit.CountedDivision.zero_route
