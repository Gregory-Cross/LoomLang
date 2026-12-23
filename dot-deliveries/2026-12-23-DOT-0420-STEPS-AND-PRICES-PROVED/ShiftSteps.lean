import BooleanSteps
namespace Digit
inductive ShiftAct where
  | amount (b : Bool)
  | testZero (b : Bool)
  | emit (b : Bool)
  deriving DecidableEq, Repr

-- Descending Horner pass, one amount action actually produced per bit.
def amountRun : List Bool → Nat × List ShiftAct
  | [] => (0,[])
  | b::bs =>
    let q:=amountRun bs
    (2*q.1+bit b,q.2++[.amount b])
theorem amount_run (xs : List Bool) :
    (amountRun xs).1=value xs ∧
    (amountRun xs).2=xs.reverse.map ShiftAct.amount :=
  by
  induction xs with
  | nil => exact ⟨rfl,rfl⟩
  | cons b bs ih =>
    simp [amountRun,value,ih.1,ih.2,List.reverse_cons,List.map_append,Nat.add_comm]
theorem amount_count (xs : List Bool) : (amountRun xs).2.length=xs.length := by
  rw [(amount_run xs).2];simp
theorem amount_room (xs : List Bool) : (amountRun xs).1 < 2^xs.length := by
  rw [(amount_run xs).1];exact value_lt _

-- An increasing copy/zero-fill emitter, recording one action per output bit.
def copyRun : List Bool → List Bool × List ShiftAct
  | [] => ([],[])
  | b::bs => let q:=copyRun bs; (b::q.1,.emit b::q.2)
theorem copy_run (xs : List Bool) :
    (copyRun xs).1=xs ∧ (copyRun xs).2=xs.map ShiftAct.emit := by
  induction xs with
  | nil => exact ⟨rfl,rfl⟩
  | cons b bs ih => simp [copyRun,ih.1,ih.2]
theorem copy_count (xs : List Bool) : (copyRun xs).2.length=xs.length := by
  rw [(copy_run xs).2];simp

def zeroRun : Nat → List Bool × List ShiftAct
  | 0 => ([],[])
  | n+1 => let z:=zeroRun n; (false::z.1,.emit false::z.2)
theorem zero_run (n : Nat) :
    (zeroRun n).1=List.replicate n false ∧ (zeroRun n).2.length=n := by
  induction n with
  | zero => exact ⟨rfl,rfl⟩
  | succ n ih => simp [zeroRun,List.replicate,ih.1,ih.2]
theorem canonical_id {xs : List Bool} (h : Canonical xs) : canon xs=xs := by
  apply canonical_inj (canon_normal _) h
  exact canon_value _
theorem canonical_zero_iff {xs : List Bool} (h : Canonical xs) :
    value xs=0 ↔ xs=[false] := by
  constructor
  · intro hv; apply canonical_inj h (Or.inl rfl); simpa [value,bit] using hv
  · intro h; rw [h];rfl

theorem normal_prepend (xs ys : List Bool) (hy : Normal ys) (h : ys≠[]) : Normal (xs++ys) := by
  induction xs with
  | nil => exact hy
  | cons x xs ih =>
    have hh : xs++ys ≠ [] := by intro hnil;cases xs <;> simp at hnil <;> contradiction
    change Normal (x::(xs++ys))
    generalize he : xs++ys = z at ih hh ⊢
    cases z with
    | nil => contradiction
    | cons y zs => exact Normal.cons _ _ _ ih

theorem normal_drop (xs : List Bool) (n : Nat) (h : Normal xs) : Normal (xs.drop n) := by
  induction h generalizing n with
  | nil => cases n <;> exact Normal.nil
  | last =>
    cases n with
    | zero => exact Normal.last
    | succ n => simpa [List.drop] using (Normal.nil)
  | cons b c cs hn ih =>
    cases n with
    | zero => exact Normal.cons _ _ _ hn
    | succ n => exact ih n

def floorOne : List Bool → List Bool
  | [] => [false]
  | x::xs => x::xs
theorem floorOne_len (xs : List Bool) : (floorOne xs).length=max 1 xs.length := by
  cases xs <;> simp [floorOne] <;> omega
theorem floorOne_canon (xs : List Bool) (h : Normal xs) : Canonical (floorOne xs) := by
  cases xs with
  | nil => exact Or.inl rfl
  | cons b bs => exact Or.inr ⟨by simp [floorOne], h⟩

-- The grouped reference zero test is needed only if width is one.
def ztest (xs : List Bool) : List ShiftAct :=
  if xs.length=1 then [.testZero (read xs 0)] else []
theorem ztest_bound (xs : List Bool) : (ztest xs).length≤1 := by
  unfold ztest; split <;> simp

def leftRun (x y : List Bool) : List Bool × List ShiftAct :=
  let q:=amountRun y
  if value x=0 then
    let z:=zeroRun 1
    (z.1,q.2++ztest x++z.2)
  else
    let z:=zeroRun q.1
    let c:=copyRun x
    (z.1++c.1,q.2++ztest x++z.2++c.2)
def leftReserve (a b : Nat) := a+2^b-1
def leftGamma (a b : Nat) := b+1+leftReserve a b

theorem left_run (x y : List Bool) (hx : Canonical x) :
    (leftRun x y).1=shl x y ∧
    (leftRun x y).1.length≤leftReserve x.length y.length ∧
    (leftRun x y).2.length=y.length+(ztest x).length+(leftRun x y).1.length ∧
    (leftRun x y).2.length≤leftGamma x.length y.length := by
  have ha:=canonical_minwidth hx
  have hv:=value_lt y
  have hz:=ztest_bound x
  have ham:=(amount_run y).1
  have hc:=amount_count y
  by_cases h : value x=0
  · have hsh:shl x y=[false] := (canonical_shift_zero x y h).1
    simp [leftRun,h,zero_run, hc,hsh,leftReserve,leftGamma,List.length_append]
    omega
  · have hn:Normal x := by
      rcases hx with hz|hn
      · subst x; exact False.elim (h rfl)
      · exact hn.2
    have hne:x≠[] := by intro he;subst x;simp at ha
    have hcan:Canonical (List.replicate (value y) false++x) :=
      Or.inr ⟨by intro he;cases x <;> simp at he ha,normal_prepend _ _ hn hne⟩
    have hsh:shl x y=List.replicate (value y) false++x := by
      unfold shl; exact canonical_id hcan
    simp [leftRun,h,ham,zero_run,copy_run, hc,copy_count,hsh,leftReserve,leftGamma,List.length_append]
    omega

-- Far predicate is the width-only comparison b>bits(a), represented as 2^(b−1)>a
-- for canonical positive widths. No amount action occurs on that route.
abbrev farRight (x y : List Bool) : Prop := x.length < 2^(y.length-1)
def lowAmount (b : Nat) := if b=1 then 0 else 2^(b-1)
def rightReserve (a b : Nat) := if a<2^(b-1) then 1 else max 1 (a-lowAmount b)
def rightGamma (a b : Nat) := if a<2^(b-1) then 1 else b+rightReserve a b

def rightRun (x y : List Bool) : List Bool × List ShiftAct :=
  if farRight x y then zeroRun 1
  else
    let q:=amountRun y
    let z:=copyRun (floorOne (x.drop q.1))
    (z.1,q.2++z.2)

theorem canonical_drop_floor (x : List Bool) (hx : Canonical x) (n : Nat) :
    Canonical (floorOne (x.drop n)) := by
  rcases hx with hz|hn
  · subst x; cases n with
    | zero => exact Or.inl rfl
    | succ n => simp [List.drop,floorOne]; exact Or.inl rfl
  · exact floorOne_canon _ (normal_drop _ _ hn.2)
theorem drop_floor_value (xs : List Bool) : value (floorOne xs)=value xs := by
  cases xs <;> rfl
theorem amount_lower (y : List Bool) (hy : Canonical y) :
    lowAmount y.length≤value y := by
  unfold lowAmount
  by_cases h:y.length=1
  · simp [h]
  · have hp:0<value y := by
      rcases hy with hz|hn
      · subst y;exact False.elim (h rfl)
      · exact normal_positive hn.2 hn.1
    simp only [h,if_false]
    exact canonical_positive_lower hy hp

theorem right_far_run (x y : List Bool) (hx : Canonical x) (hy : Canonical y)
    (h : farRight x y) :
    (rightRun x y).1=shr x y ∧ (rightRun x y).1=[false] ∧
    (rightRun x y).2.length=1 := by
  have ha:=canonical_minwidth hx
  have hp:0<value y := by
    rcases hy with hz|hn
    · subst y;unfold farRight at h;simp at h;omega
    · exact normal_positive hn.2 hn.1
  have hzero:=far_right x y hy hp h
  simp [rightRun,h,zero_run,hzero]
theorem right_near_run (x y : List Bool) (hx : Canonical x) (hy : Canonical y)
    (h : ¬farRight x y) :
    (rightRun x y).1=shr x y ∧
    (rightRun x y).1.length≤rightReserve x.length y.length ∧
    (rightRun x y).2.length=y.length+(rightRun x y).1.length ∧
    (rightRun x y).2.length≤rightGamma x.length y.length := by
  have ham:=(amount_run y).1
  have hc:=amount_count y
  have hl:=amount_lower y hy
  have hh: x.length≥2^(y.length-1) := by unfold farRight at h;omega
  have he:floorOne (x.drop (value y))=shr x y := by
    unfold shr
    apply canonical_inj (canonical_drop_floor x hx _) (canon_normal _)
    rw [drop_floor_value,canon_value]
  have hlen: (floorOne (x.drop (value y))).length=max 1 (x.length-value y) := by
    rw [floorOne_len,List.length_drop]
  simp [rightRun,h,ham,copy_run,copy_count,hc,he,rightReserve,rightGamma,show ¬x.length<2^(y.length-1) by omega]
  rw [←he,hlen]
  omega

theorem right_run (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    (rightRun x y).1=shr x y ∧
    (rightRun x y).1.length≤rightReserve x.length y.length ∧
    (rightRun x y).2.length≤rightGamma x.length y.length := by
  by_cases h:farRight x y
  · have hh:=right_far_run x y hx hy h
    exact ⟨hh.1,by simp [hh.2.1,rightReserve,h],by simp [hh.2.2,rightGamma,h]⟩
  · have hh:=right_near_run x y hx hy h
    exact ⟨hh.1,hh.2.1,hh.2.2.2⟩

-- Every intermediate Horner accumulator is a suffix already consumed.
theorem amount_suffix_room (xs : List Bool) (k : Nat) :
    (amountRun (xs.drop k)).1 < 2^xs.length := by
  have h:=amount_room (xs.drop k)
  have hpow : 2^(xs.drop k).length ≤ 2^xs.length := by
    apply Nat.pow_le_pow_of_le_right (by decide)
    rw [List.length_drop];omega
  exact Nat.lt_of_lt_of_le h hpow
theorem output_prefix_room (xs : List Bool) (n R : Nat) (h : xs.length≤R) :
    (xs.take n).length≤R := by rw [take_len];omega
theorem left_index_bound (a n i : Nat) (h : i<a+n) (hi : n≤i) : i-n<a := by omega
theorem right_index_bound (a n i : Nat) (h : i<a-n) : i+n<a := by omega

def leftGammaTight (a b : Nat) := b+(if a=1 then 1 else 0)+leftReserve a b
theorem ztest_exact (x : List Bool) :
    (ztest x).length=(if x.length=1 then 1 else 0) := by
  unfold ztest;split <;> simp
theorem left_tighter (x y : List Bool) (hx : Canonical x) :
    (leftRun x y).2.length≤leftGammaTight x.length y.length := by
  have h:=left_run x y hx
  rw [h.2.2.1,ztest_exact]
  unfold leftGammaTight
  omega
theorem left_at_max (x y : List Bool) (hx : Canonical x)
    (hp : value x≠0) (hy : value y=2^y.length-1) :
    (leftRun x y).2.length=leftGammaTight x.length y.length := by
  have ha:=canonical_minwidth hx
  have hv:=Nat.two_pow_pos y.length
  unfold leftRun leftGammaTight leftReserve
  simp [hp,(amount_run y).1,amount_count,zero_run,copy_count,ztest_exact,hy]
  omega
theorem right_near_width (x y : List Bool) (h : ¬farRight x y) :
    (rightRun x y).1.length=max 1 (x.length-value y) := by
  simp [rightRun,h,(amount_run y).1,copy_run,floorOne_len,List.length_drop]
theorem right_at_min (x y : List Bool) (hx : Canonical x) (hy : Canonical y)
    (h : ¬farRight x y) (he : value y=lowAmount y.length) :
    (rightRun x y).2.length=rightGamma x.length y.length := by
  have hh:=right_near_run x y hx hy h
  rw [hh.2.2.1,right_near_width x y h,he]
  simp [rightGamma,rightReserve,h]

-- Distinction: if the C near-route singleton zero check is separately charged
-- in addition to the logical emitted bit, the sharp SHR quote cannot cover it.
def extraRight (x y : List Bool) :=
  (rightRun x y).2.length+(if farRight x y then 0 else (ztest x).length)
theorem extra_right_counterexample :
    extraRight [true] [false] > rightGamma 1 1 := by decide
-- Closer grouping of lines 82--91: zero-test lane on near route; calloc
-- supplies zero on x=0, so the explicit emitter is bypassed. The zero-test
-- abstraction is singleton-width only (raw uint32 limb reads are not modeled).
def rightCGroup (x y : List Bool) : List Bool × List ShiftAct :=
  if farRight x y then zeroRun 1
  else
    let q:=amountRun y
    if value x=0 then ([false],q.2++ztest x)
    else let z:=copyRun (floorOne (x.drop q.1)); (z.1,q.2++ztest x++z.2)
theorem right_C_group (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    (rightCGroup x y).1=shr x y ∧
    (rightCGroup x y).2.length≤rightGamma x.length y.length+1 := by
  by_cases hf:farRight x y
  · have h:=right_far_run x y hx hy hf
    simp [rightCGroup,hf,zero_run,h.2.1,rightGamma]
    rw [←h.1,h.2.1]
  · have h:=right_near_run x y hx hy hf
    have ham:=(amount_run y).1
    have hcc:=amount_count y
    have hz:=ztest_bound x
    by_cases hzero:value x=0
    · have hr:shr x y=[false] := (canonical_shift_zero x y hzero).2
      simp [rightCGroup,hf,hzero,hcc,hr,rightGamma,rightReserve]
      omega
    · have he:(copyRun (floorOne (x.drop (value y)))).1=shr x y := by
        simpa [rightRun,hf,ham] using h.1
      have hl:(rightCGroup x y).2.length=(rightRun x y).2.length+(ztest x).length := by
        simp [rightCGroup,rightRun,hf,hzero,List.length_append];omega
      exact ⟨by simpa [rightCGroup,hf,hzero,ham] using he,by rw [hl];have hh:=h.2.2.2;omega⟩
theorem right_C_group_counterexample :
    (rightCGroup [true] [false]).2.length > rightGamma 1 1 := by decide

theorem left_zero_run (x y : List Bool) (hx : Canonical x) (h : value x=0) :
    (leftRun x y).1=[false] ∧ (leftRun x y).2.length=y.length+2 := by
  have he: x=[false] := (canonical_zero_iff hx).mp h
  subst x
  simp [leftRun,value,bit,zero_run,amount_count,ztest,List.length_append]
theorem right_zero_run (x y : List Bool) (hx : Canonical x) (hy : Canonical y) (h : value x=0) :
    (rightRun x y).1=[false] := by rw [(right_run x y hx hy).1,(canonical_shift_zero x y h).2]
end Digit
