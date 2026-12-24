import LoomE3.Programs.Pell

namespace LoomE3

namespace Pell501
open Pell

def data (u : State) : Nat × Nat × Nat := (u.m,u.z,u.a)
def complete (d a0 : Nat) (L : Nat) : Prop :=
  0<L ∧ data (state d a0 L)=(a0,1,2*a0) ∧
  ∀ i, 0<i → i<L → (state d a0 i).z ≠ 1

theorem rowsUnique (d a0 : Nat) (u : State) (m z a : Nat)
    (hp : 0<u.z) (hz : 0<z)
    (hm : m+u.m=u.a*u.z) (he : d=m*m+u.z*z)
    (ha : a*z≤a0+m) (hb : a0+m<(a+1)*z) :
    data (next d a0 u)=(m,z,a) := by
  have hM : u.z*u.a-u.m=m := by rw [Nat.mul_comm]; omega
  have hD : d-m*m=u.z*z := by omega
  have hZ : (d-m*m)/u.z=z := by rw [hD,Nat.mul_div_cancel_left _ hp]
  have hA : (a0+m)/z=a := by
    have hl := (Nat.le_div_iff_mul_le hz).2 ha
    have hh := (Nat.div_lt_iff_lt_mul hz).2 hb
    omega
  simp [data,next,hM,hZ,hA]

theorem dataCongr (d a0 : Nat) (u v : State) (h : data u=data v) :
    data (next d a0 u)=data (next d a0 v) := by
  simp [data] at h
  obtain ⟨hm,hz,ha⟩ := h
  simp [data,next,hm,hz,ha]

theorem zOneTerminal (d a0 i : Nat) (h : floorBound d a0)
    (hz : (state d a0 (i+1)).z=1) :
    data (state d a0 (i+1))=(a0,1,2*a0) := by
  let u:=state d a0 i
  let v:=state d a0 (i+1)
  have hf := floorInvariant d a0 i h
  change floorInv d a0 u at hf
  obtain ⟨hm,hmhi,hzv,_,he⟩ := floorExact d a0 u h hf
  change v.m≤a0 at hmhi
  change d-v.m*v.m=u.z*v.z at he
  change v.z=1 at hz
  rw [hz,Nat.mul_one] at he
  have hA : 1≤u.a := hf.2.2.2.1
  have hM : v.m=u.z*u.a-u.m := rfl
  have hM' : v.m+u.m=u.z*u.a := by omega
  have hmul := Nat.mul_le_mul_left u.z hA
  have hU : u.m≤a0 := hf.2.1
  have hsq := Nat.mul_self_le_mul_self hmhi
  have hd := h.1
  have hD : d=v.m*v.m+u.z := by omega
  have hma : v.m=a0 := by
    apply Nat.le_antisymm hmhi
    apply Nat.le_of_not_lt; intro hlt
    have hi : 1≤a0-v.m := by omega
    have hh := Nat.mul_le_mul_right (a0+v.m) hi
    have hId : (a0-v.m)*(a0+v.m)=a0*a0-v.m*v.m := by
      rcases Nat.exists_eq_add_of_le hmhi with ⟨k,hk⟩
      rw [hk]
      grind only
    rw [hId] at hh
    omega
  have hAv : v.a=(a0+v.m)/v.z := rfl
  change data v=(a0,1,2*a0)
  simp [data,hma,hz,hAv,Nat.two_mul]

theorem dataRepeat (d a0 L j : Nat) (hc : complete d a0 L) (hj : 0<j) :
    data (state d a0 (L+j))=data (state d a0 j) := by
  induction j with
  | zero => omega
  | succ j ih =>
    by_cases hj0 : j=0
    · subst j
      have h := hc.2.1
      simp [data] at h
      obtain ⟨hm,hz,ha⟩ := h
      change data (next d a0 (state d a0 L))=data (next d a0 (start a0))
      have e : 2*a0-a0=a0 := by omega
      simp [data,next,start,hm,hz,ha,e]
    · change data (next d a0 (state d a0 (L+j)))=data (next d a0 (state d a0 j))
      exact dataCongr d a0 _ _ (ih (by omega))

def detAt (d a0 i : Nat) : Int :=
  let u := state d a0 i
  (u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)

theorem detFlip (d a0 i : Nat) : detAt d a0 (i+1) = -detAt d a0 i := by
  simp only [detAt,state,next,Int.natCast_add,Int.natCast_mul]
  grind only

theorem detParity (d a0 i : Nat) : detAt d a0 i = if i%2=0 then -1 else 1 := by
  induction i with
  | zero => simp [detAt,state,start]
  | succ i ih =>
    rw [detFlip,ih]
    split <;> split <;> omega

theorem indexNorm (d a0 i : Nat) (h : floorBound d a0) :
    let u:=state d a0 i
    (u.p:Int)*(u.p:Int)-(d:Int)*(u.q:Int)*(u.q:Int) =
      ((state d a0 (i+1)).z:Int)*(if i%2=0 then -1 else 1) := by
  intro u
  have he := normSign d a0 i h
  change (u.p:Int)*(u.p:Int)-(d:Int)*(u.q:Int)*(u.q:Int)=((state d a0 (i+1)).z:Int)*_
  have hd := detParity d a0 i
  change ((u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)) = _ at hd
  rw [←hd]
  exact he

theorem hitIff (d a0 i : Nat) (h : floorBound d a0) :
    hit d (state d a0 i) ↔ (state d a0 (i+1)).z=1 ∧ i%2=1 := by
  have he := indexNorm d a0 i h
  dsimp only at he
  have hz := (floorInvariant d a0 (i+1) h).1
  unfold hit
  have hcast : ((state d a0 i).p:Int)*((state d a0 i).p:Int)
        = (d:Int)*((state d a0 i).q:Int)*((state d a0 i).q:Int)+1 ↔
        (state d a0 i).p*(state d a0 i).p=d*(state d a0 i).q*(state d a0 i).q+1 := by
    constructor
    · intro hh
      apply Int.ofNat_inj.mp
      simpa [Int.natCast_add,Int.natCast_mul] using hh
    · intro hh
      have hI := congrArg Int.ofNat hh
      simpa [Int.natCast_add,Int.natCast_mul] using hI
  rw [←hcast]
  split at he <;> simp at he <;> omega

theorem noBeforePeriod (d a0 L i : Nat) (h : floorBound d a0)
    (hc : complete d a0 L) (hi : i+1<L) : ¬ hit d (state d a0 i) := by
  intro hh
  have haveZ := ((hitIff d a0 i h).1 hh).1
  exact hc.2.2 (i+1) (by omega) hi haveZ

theorem noSecondInterior (d a0 L i : Nat) (h : floorBound d a0)
    (hc : complete d a0 L) (hi : L<i+1) (hj : i+1<2*L) :
    ¬ hit d (state d a0 i) := by
  intro hh
  have haveZ := ((hitIff d a0 i h).1 hh).1
  let j := i+1-L
  have hj0 : 0<j := by omega
  have hjL : j<L := by omega
  have hrepeat := dataRepeat d a0 L j hc hj0
  have he : L+j=i+1 := by omega
  rw [he] at hrepeat
  simp [data] at hrepeat
  exact hc.2.2 j hj0 hjL (hrepeat.2.1.symm.trans haveZ)

theorem firstIndex (d a0 L : Nat) (h : floorBound d a0) (hc : complete d a0 L) :
    let i := if L%2=0 then L-1 else 2*L-1
    hit d (state d a0 i) ∧ ∀ j, j<i → ¬ hit d (state d a0 j) := by
  intro i
  have hL := hc.1
  have hZ : (state d a0 L).z=1 := by have hh:=hc.2.1; simp [data] at hh; omega
  by_cases hEven : L%2=0
  · have hi : i=L-1 := by simp [i,hEven]
    have hiL : i+1=L := by omega
    refine ⟨(hitIff d a0 i h).2 ⟨by rw [hiL]; exact hZ,by omega⟩,?_⟩
    intro j hj
    exact noBeforePeriod d a0 L j h hc (by omega)
  · have hi : i=2*L-1 := by simp [i,hEven]
    have hiL : i+1=L+L := by omega
    have hrep := dataRepeat d a0 L L hc hL
    simp [data] at hrep
    refine ⟨(hitIff d a0 i h).2 ⟨by rw [hiL,hrep.2.1]; exact hZ,by omega⟩,?_⟩
    intro j hj
    by_cases hh : j+1<L
    · exact noBeforePeriod d a0 L j h hc hh
    · by_cases hh2 : j+1=L
      · intro hhit
        have he := (hitIff d a0 j h).1 hhit
        omega
      · exact noSecondInterior d a0 L j h hc (by omega) (by omega)

def mulUnit (d : Nat) (u v : State) : Nat × Nat :=
  (u.p*v.p+d*u.q*v.q,u.p*v.q+u.q*v.p)
def shiftEq (d : Nat) (u v w : State) : Prop :=
  w.p=u.p*v.p+d*u.q*v.q ∧ w.q=u.p*v.q+u.q*v.p ∧
  w.r=u.p*v.r+d*u.q*v.s ∧ w.s=u.p*v.s+u.q*v.r

theorem shiftZero (d a0 L : Nat) (h : floorBound d a0) (hc : complete d a0 L) :
    shiftEq d (state d a0 (L-1)) (state d a0 0) (state d a0 L) := by
  let u := state d a0 (L-1)
  let v := state d a0 L
  have hL := hc.1
  have he : L-1+1=L := by omega
  have hv : v=next d a0 u := by
    change state d a0 L=next d a0 (state d a0 (L-1))
    calc
      state d a0 L = state d a0 (L-1+1) := congrArg (state d a0) he.symm
      _ = next d a0 (state d a0 (L-1)) := rfl
  have hd := hc.2.1
  change data v=(a0,1,2*a0) at hd
  simp [data] at hd
  obtain ⟨hm,hz,ha⟩ := hd
  have ht := tailInvariant d a0 (L-1) h
  change tailInv d a0 u at ht
  unfold tailInv at ht
  rw [←hv,hm,hz] at ht
  simp at ht
  have hp : v.p=v.a*u.p+u.r := by rw [hv]; rfl
  have hq : v.q=v.a*u.q+u.s := by rw [hv]; rfl
  have hr : v.r=u.p := by rw [hv]; rfl
  have hs : v.s=u.q := by rw [hv]; rfl
  change shiftEq d u (start a0) v
  unfold shiftEq
  simp only [start,Nat.mul_one,Nat.mul_zero,Nat.add_zero,Nat.zero_add]
  refine ⟨?_,?_,hr,hs⟩
  · apply Int.ofNat_inj.mp
    rw [hp,ha]
    simp only [Int.natCast_add,Int.natCast_mul]
    grind only
  · apply Int.ofNat_inj.mp
    rw [hq,ha]
    simp only [Int.natCast_add,Int.natCast_mul]
    grind only

theorem shiftStep (d a0 : Nat) (u v w : State)
    (h : shiftEq d u v w) (ha : (next d a0 w).a=(next d a0 v).a) :
    shiftEq d u (next d a0 v) (next d a0 w) := by
  obtain ⟨h1,h2,h3,h4⟩ := h
  unfold shiftEq
  change (next d a0 w).a*w.p+w.r=u.p*((next d a0 v).a*v.p+v.r)+d*u.q*((next d a0 v).a*v.q+v.s) ∧
    (next d a0 w).a*w.q+w.s=u.p*((next d a0 v).a*v.q+v.s)+u.q*((next d a0 v).a*v.p+v.r) ∧
    w.p=u.p*v.p+d*u.q*v.q ∧ w.q=u.p*v.q+u.q*v.p
  rw [ha]
  refine ⟨?_,?_,h1,h2⟩
  · rw [h1,h3]
    grind only
  · rw [h2,h4]
    grind only

theorem shiftAll (d a0 L j : Nat) (h : floorBound d a0) (hc : complete d a0 L) :
    shiftEq d (state d a0 (L-1)) (state d a0 j) (state d a0 (L+j)) := by
  induction j with
  | zero => simpa using shiftZero d a0 L h hc
  | succ j ih =>
    have hd := dataRepeat d a0 L (j+1) hc (by omega)
    simp [data] at hd
    exact shiftStep d a0 _ _ _ ih hd.2.2

def answer (d a0 L : Nat) : Nat × Nat :=
  let u := state d a0 (L-1)
  if L%2=0 then (u.p,u.q) else (2*u.p*u.p+1,2*u.p*u.q)

theorem answerIndex (d a0 L : Nat) (h : floorBound d a0) (hc : complete d a0 L) :
    let i := if L%2=0 then L-1 else 2*L-1
    answer d a0 L = ((state d a0 i).p,(state d a0 i).q) := by
  intro i
  by_cases hEven : L%2=0
  · simp [answer,i,hEven]
  · have hh := hc.1
    have hi : i=2*L-1 := by simp [i,hEven]
    have hShift := shiftAll d a0 L (L-1) h hc
    have he : L+(L-1)=i := by omega
    rw [he] at hShift
    obtain ⟨hp,hq,_,_⟩ := hShift
    have hn := indexNorm d a0 (L-1) h
    dsimp only at hn
    have hN : L-1+1=L := by omega
    rw [hN] at hn
    have hz : (state d a0 L).z=1 := by have hh:=hc.2.1; simp [data] at hh; omega
    have heven : (L-1)%2=0 := by omega
    simp [hz,heven] at hn
    have hnat : (state d a0 (L-1)).p*(state d a0 (L-1)).p+1=d*(state d a0 (L-1)).q*(state d a0 (L-1)).q := by
      apply Int.ofNat_inj.mp
      simp only [Int.natCast_add,Int.natCast_mul]
      omega
    unfold answer
    rw [ite_eq_right hEven]
    apply Prod.ext
    · change 2*(state d a0 (L-1)).p*(state d a0 (L-1)).p+1=(state d a0 i).p
      rw [hp]
      grind only
    · change 2*(state d a0 (L-1)).p*(state d a0 (L-1)).q=(state d a0 i).q
      rw [hq]
      grind only

theorem acceptedSmallest (d a0 L x y : Nat) (h : floorBound d a0)
    (hc : complete d a0 L) (ha : answer d a0 L=(x,y)) :
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧
    ∀ X Y : Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X := by
  let i := if L%2=0 then L-1 else 2*L-1
  have hp := answerIndex d a0 L h hc
  change answer d a0 L=((state d a0 i).p,(state d a0 i).q) at hp
  rw [ha] at hp
  have hx := congrArg Prod.fst hp
  have hy := congrArg Prod.snd hp
  simp only at hx hy
  have hfirst := firstIndex d a0 L h hc
  change hit d (state d a0 i) ∧ (∀ j, j<i → ¬ hit d (state d a0 j)) at hfirst
  have hpos := posInvariant d a0 i h
  refine ⟨by rw [hx]; exact hpos.1,by rw [hy]; exact hpos.2.1,?_,?_⟩
  · rw [hx,hy]
    exact hfirst.1
  · intro X Y hY hsol
    rw [hx,hy]
    exact firstHit_minimal d a0 i X Y h hfirst.1 hfirst.2 hY hsol



abbrev Row := Nat × Nat × Nat

def rowOK (d a0 : Nat) (u : State) (r : Row) : Prop :=
  let (m,z,a) := r
  m ≤ a0 ∧ 0 < z ∧ 0 < a ∧ m+u.m=u.a*u.z ∧
  d=m*m+u.z*z ∧ a*z≤a0+m ∧ a0+m<(a+1)*z

def checkedRows (d a0 : Nat) (u : State) : List Row → Prop
  | [] => False
  | [r] => rowOK d a0 u r ∧ r=(a0,1,2*a0)
  | r::r'::rs => rowOK d a0 u r ∧ 1<r.2.1 ∧ checkedRows d a0 (next d a0 u) (r'::rs)

def advance (d a0 : Nat) (u : State) : Nat → State
  | 0 => u
  | n+1 => advance d a0 (next d a0 u) n

theorem advanceShift (d a0 i n : Nat) :
    advance d a0 (state d a0 i) n = state d a0 (i+n) := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    change advance d a0 (state d a0 (i+1)) n=state d a0 (i+(n+1))
    rw [ih]
    have he : i+1+n=i+(n+1) := by omega
    rw [he]

theorem rowMatches (d a0 i : Nat) (r : Row) (h : floorBound d a0)
    (hc : rowOK d a0 (state d a0 i) r) :
    data (state d a0 (i+1))=r := by
  rcases r with ⟨m,z,a⟩
  have hh := (floorInvariant d a0 i h).1
  exact rowsUnique d a0 _ m z a hh hc.2.1 hc.2.2.2.1 hc.2.2.2.2.1 hc.2.2.2.2.2.1 hc.2.2.2.2.2.2

theorem checkedFinal (d a0 i : Nat) (rs : List Row) (h : floorBound d a0)
    (hc : checkedRows d a0 (state d a0 i) rs) :
    0<rs.length ∧ data (state d a0 (i+rs.length))=(a0,1,2*a0) := by
  induction rs generalizing i with
  | nil => exact False.elim hc
  | cons r rs ih =>
    cases rs with
    | nil =>
      change rowOK d a0 (state d a0 i) r ∧ r=(a0,1,2*a0) at hc
      have hm := rowMatches d a0 i r h hc.1
      simp only [List.length_cons,List.length_nil]
      exact ⟨by omega,hm.trans hc.2⟩
    | cons r' rs' =>
      change rowOK d a0 (state d a0 i) r ∧ 1<r.2.1 ∧ checkedRows d a0 (state d a0 (i+1)) (r'::rs') at hc
      have hr := ih (i:=i+1) hc.2.2
      have he : i+((r::r'::rs').length)=i+1+(r'::rs').length := by simp; omega
      rw [he]
      exact ⟨by simp,hr.2⟩

theorem checkedInterior (d a0 i k : Nat) (rs : List Row) (h : floorBound d a0)
    (hc : checkedRows d a0 (state d a0 i) rs) (hk : 0<k) (hkl : k<rs.length) :
    (state d a0 (i+k)).z≠1 := by
  induction rs generalizing i k with
  | nil => simp at hkl
  | cons r rs ih =>
    cases rs with
    | nil => simp at hkl; omega
    | cons r' rs' =>
      change rowOK d a0 (state d a0 i) r ∧ 1<r.2.1 ∧ checkedRows d a0 (state d a0 (i+1)) (r'::rs') at hc
      by_cases h1 : k=1
      · rw [h1]
        have hm := rowMatches d a0 i r h hc.1
        unfold data at hm
        have hz := congrArg (fun a : Row => a.2.1) hm
        simp at hz
        omega
      · have he : i+k=i+1+(k-1) := by omega
        rw [he]
        exact ih (i:=i+1) (k:=k-1) hc.2.2 (by omega) (by simp at hkl ⊢; omega)

theorem checkedComplete (d a0 : Nat) (rs : List Row) (h : floorBound d a0)
    (hc : checkedRows d a0 (start a0) rs) :
    complete d a0 rs.length := by
  obtain ⟨hp,hf⟩ := checkedFinal d a0 0 rs h hc
  refine ⟨hp,by simpa using hf,?_⟩
  intro j hj hjl
  have hh := checkedInterior d a0 0 j rs h hc hj hjl
  simpa using hh

theorem checkedAnswerSmallest (d a0 x y : Nat) (rs : List Row)
    (h : floorBound d a0) (hc : checkedRows d a0 (start a0) rs)
    (ha : answer d a0 rs.length=(x,y)) :
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧
    ∀ X Y : Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X :=
  acceptedSmallest d a0 rs.length x y h (checkedComplete d a0 rs h hc) ha


-- Exact value-level trace of the shelf's ladder definition; not a theorem
-- that LoomE3.Computes constructs this relation (that bridge remains open).
inductive Ladder : Nat → Nat → Nat → Nat → Nat → Prop where
  | stop (n s w : Nat) (h : n<s) : Ladder n s w 0 n
  | take (n s w c r : Nat) (h : s≤n) (h' : s≤r)
      (sub : Ladder n (s+s) (w+w) c r) : Ladder n s w (c+w) (r-s)
  | skip (n s w c r : Nat) (h : s≤n) (h' : r<s)
      (sub : Ladder n (s+s) (w+w) c r) : Ladder n s w c r

theorem ladderExact (n s w c r b : Nat) (h : Ladder n s w c r)
    (hb : w=b*s) (hs : 0<s) : c+b*r=b*n ∧ r<s := by
  induction h with
  | stop s w h => simp [h]
  | take s w c r h h' sub ih =>
    have hi : w+w=b*(s+s) := by rw [hb,Nat.mul_add]
    obtain ⟨he,hr⟩ := ih hi (by omega)
    have he' := Nat.sub_add_cancel h'
    have he2 := congrArg (fun v => b*v) he'
    rw [Nat.mul_add] at he2
    rw [hb]
    exact ⟨by omega,by omega⟩
  | skip s w c r h h' sub ih =>
    have hi : w+w=b*(s+s) := by rw [hb,Nat.mul_add]
    exact ⟨(ih hi (by omega)).1,h'⟩

theorem ladderMul (n b c r : Nat) (h : Ladder n 1 b c r) : c=b*n := by
  have hh := ladderExact n 1 b c r b h (by simp) (by omega)
  have hr : r=0 := by omega
  simpa [hr] using hh.1

#print axioms ladderMul
#print axioms checkedAnswerSmallest
#print axioms zOneTerminal
#print axioms rowsUnique
#print axioms dataRepeat
#print axioms firstIndex
#print axioms shiftAll
#print axioms acceptedSmallest
end Pell501

end LoomE3
