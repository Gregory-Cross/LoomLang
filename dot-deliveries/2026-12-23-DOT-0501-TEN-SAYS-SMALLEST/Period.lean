import Std
namespace Pell495
structure State where
  m : Nat
  z : Nat
  a : Nat
  p : Nat
  q : Nat
  r : Nat
  s : Nat
deriving Repr
def start (a0 : Nat) : State := ⟨0,1,a0,a0,1,1,0⟩
def next (d a0 : Nat) (u : State) : State :=
  let m := u.z*u.a-u.m
  let z := (d-m*m)/u.z
  let a := (a0+m)/z
  ⟨m,z,a,a*u.p+u.r,a*u.q+u.s,u.p,u.q⟩
def state (d a0 : Nat) : Nat → State
  | 0 => start a0
  | n+1 => next d a0 (state d a0 n)
def floorBound (d a0 : Nat) : Prop :=
  a0*a0 < d ∧ d < (a0+1)*(a0+1)
def hit (d : Nat) (u : State) : Prop := u.p*u.p = d*u.q*u.q+1
def invariant (d a0 : Nat) (u : State) : Prop :=
  0 < u.z ∧ u.m ≤ a0 ∧ u.z ≤ a0+u.m ∧ 1 ≤ u.a ∧
  u.a*u.z ≤ a0+u.m ∧ a0+u.m < (u.a+1)*u.z ∧
  u.z ∣ d-u.m*u.m ∧
  0 < u.p ∧ 0 < u.q ∧ 0 < u.r ∧ u.s ≤ u.q ∧
  ((u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)=1 ∨
   (u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)= -1) ∧
  ((next d a0 u).m:Int)*(u.p:Int)-(d:Int)*(u.q:Int)= -((next d a0 u).z:Int)*(u.r:Int) ∧
  (u.p:Int)-((next d a0 u).m:Int)*(u.q:Int)=((next d a0 u).z:Int)*(u.s:Int)
theorem divisorAdvance (d m z a t : Int) (h : d-m*m=z*t) :
  d-(z*a-m)*(z*a-m) = z*(t-z*a*a+2*a*m) := by
  grind
theorem floorNext (d a0 m z a t : Int)
    (ha0 : 1≤a0) (hl : a0*a0<d) (hu : d<(a0+1)*(a0+1))
    (hm : 0≤m ∧ m≤a0) (hz : 0<z) (ha : 1≤a)
    (hf : a*z≤a0+m ∧ a0+m<(a+1)*z)
    (ht : d-m*m=z*t) :
    let M := z*a-m
    let Z := t-z*a*a+2*a*m
    0≤M ∧ M≤a0 ∧ 0<Z ∧ Z≤a0+M ∧ d-M*M=z*Z := by
  let M := z*a-m
  let Z := t-z*a*a+2*a*m
  change 0≤M ∧ M≤a0 ∧ 0<Z ∧ Z≤a0+M ∧ d-M*M=z*Z
  have hMhigh : M≤a0 := by grind
  have hfloor : a0<M+z := by grind
  have hMlow : 0≤M := by
    by_cases hzm : z≤m
    · omega
    · have h : 0≤z*(a-1) := Int.mul_nonneg (by omega) (by omega)
      grind
  have he : d-M*M=z*Z := divisorAdvance d m z a t ht
  have hm2 : 0≤(a0-M)*(a0+M) := Int.mul_nonneg (by omega) (by omega)
  have hd : 0<d-M*M := by grind
  have hZpos : 0<Z := by
    by_cases h : Z≤0
    · have hh : z*Z≤0 := Int.mul_nonpos_of_nonneg_of_nonpos (by omega) h
      omega
    · omega
  have hZhi : Z≤a0+M := by
    by_cases h : Z≤a0+M
    · exact h
    · have h1 : 0≤(z-(a0+1-M))*(a0+1+M) :=
        Int.mul_nonneg (by omega) (by omega)
      have h2 : 0≤z*(Z-(a0+1+M)) := Int.mul_nonneg (by omega) (by omega)
      grind
  exact ⟨hMlow,hMhigh,hZpos,hZhi,he⟩

theorem tailInit (d a0 : Int) :
    a0*a0-d*1= -(d-a0*a0)*1 ∧ a0-a0*1=(d-a0*a0)*0 := by grind

theorem tailStep (d m z a M Z p q r s : Int)
    (hz0 : z≠0) (hm : M=z*a-m) (hz : d-M*M=z*Z)
    (h1 : m*p-d*q= -z*r) (h2 : p-m*q=z*s) :
    M*(a*p+r)-d*(a*q+s)= -Z*p ∧
    (a*p+r)-M*(a*q+s)=Z*q := by
  have hp : z*(a*p+r)=M*p+d*q := by grind
  have hq : z*(a*q+s)=M*q+p := by grind
  have hp' : z*(M*(a*p+r)-d*(a*q+s)) = z*(-Z*p) := by grind
  have hq' : z*((a*p+r)-M*(a*q+s))=z*(Z*q) := by grind
  exact ⟨Int.eq_of_mul_eq_mul_left hz0 hp' ,Int.eq_of_mul_eq_mul_left hz0 hq'⟩
theorem quotientFloor (n z : Int) (hz : 0<z) (hn : z≤n) :
    1≤n/z ∧ (n/z)*z≤n ∧ n<((n/z)+1)*z := by
  have he := Int.ediv_mul_add_emod n z
  have hr := Int.emod_nonneg n (by omega : z≠0)
  have ht := Int.emod_lt_of_pos n hz
  have h1 : 1≤n/z := (Int.le_ediv_iff_mul_le hz).2 (by simpa using hn)
  exact ⟨h1, by omega, by grind⟩
def floorInv (d a0 : Nat) (u : State) : Prop :=
  0 < u.z ∧ u.m ≤ a0 ∧ u.z ≤ a0+u.m ∧ 1 ≤ u.a ∧
  u.a*u.z ≤ a0+u.m ∧ a0+u.m < (u.a+1)*u.z ∧ u.z ∣ d-u.m*u.m

theorem floorAtZero (d a0 : Nat) (h : floorBound d a0) :
    floorInv d a0 (start a0) := by
  have ha : 1 ≤ a0 := by
    by_cases h0 : a0=0
    · simp [floorBound,h0] at h; omega
    · omega
  simp [floorInv,start,ha]

theorem floorLift (d a0 : Nat) (u : State) (h : floorBound d a0)
    (hf : floorInv d a0 u) :
    ∃ t : Int, 0 ≤ (u.z:Int)*(u.a:Int)-(u.m:Int) ∧
      (u.z:Int)*(u.a:Int)-(u.m:Int) ≤ (a0:Int) ∧
      0 < t ∧ t ≤ (a0:Int)+(u.z:Int)*(u.a:Int)-(u.m:Int) ∧
      (d:Int)-((u.z:Int)*(u.a:Int)-(u.m:Int))*((u.z:Int)*(u.a:Int)-(u.m:Int))=(u.z:Int)*t := by
  obtain ⟨hz,hm,hzbound,ha,hlo,hhi,hdiv⟩ := hf
  have ha0 : 1≤a0 := by
    by_cases h0 : a0=0
    · simp [floorBound,h0] at h; omega
    · omega
  have hm2 := Nat.mul_self_le_mul_self hm
  have hd2 : u.m*u.m ≤ d := by have hh:=h.1; omega
  obtain ⟨t,ht⟩ := hdiv
  have hI : (d:Int)-(u.m:Int)*(u.m:Int)=(u.z:Int)*(t:Int) := by
    have hi := congrArg Int.ofNat ht
    simpa [Int.natCast_sub hd2,Int.natCast_mul] using hi
  have hlI : (a0:Int)*(a0:Int)<(d:Int) := by
    have hi := Int.ofNat_lt.mpr h.1
    simpa [Int.natCast_mul] using hi
  have huI : (d:Int)<((a0:Int)+1)*((a0:Int)+1) := by
    have hi := Int.ofNat_lt.mpr h.2
    simpa [Int.natCast_mul,Int.natCast_add] using hi
  have hloI : (u.a:Int)*(u.z:Int) ≤ (a0:Int)+(u.m:Int) := by
    have hi := Int.ofNat_le.mpr hlo
    simpa [Int.natCast_mul,Int.natCast_add] using hi
  have hhiI : (a0:Int)+(u.m:Int)<((u.a:Int)+1)*(u.z:Int) := by
    have hi := Int.ofNat_lt.mpr hhi
    simpa [Int.natCast_mul,Int.natCast_add] using hi
  obtain ⟨hM0,hMhi,hZ0,hZhi,he⟩ := floorNext d a0 u.m u.z u.a t (by omega) hlI huI
    ⟨by omega,by omega⟩ (by omega) (by omega) ⟨hloI,hhiI⟩ hI
  refine ⟨(t:Int)-(u.z:Int)*(u.a:Int)*(u.a:Int)+2*(u.a:Int)*(u.m:Int),hM0,hMhi,hZ0,?_,he⟩
  omega

theorem floorExact (d a0 : Nat) (u : State) (h : floorBound d a0)
    (hf : floorInv d a0 u) :
    u.m ≤ u.z*u.a ∧ (next d a0 u).m ≤ a0 ∧
    0 < (next d a0 u).z ∧ (next d a0 u).z ≤ a0+(next d a0 u).m ∧
    d-(next d a0 u).m*(next d a0 u).m = u.z*(next d a0 u).z := by
  obtain ⟨t,hM0,hMhi,hZ0,hZhi,he⟩ := floorLift d a0 u h hf
  have hmul : u.m ≤ u.z*u.a := by
    apply Int.ofNat_le.mp
    simpa [Int.natCast_mul] using (show (u.m:Int) ≤ (u.z:Int)*(u.a:Int) by omega)
  let M := (next d a0 u).m
  let Z := (next d a0 u).z
  have hM : (M:Int)=(u.z:Int)*(u.a:Int)-(u.m:Int) := by
    simp [M,next,Int.natCast_sub hmul,Int.natCast_mul]
  have hMN : M ≤ a0 := by omega
  have hM2 := Nat.mul_self_le_mul_self hMN
  have hdM : M*M ≤ d := by have hh:=h.1; omega
  have hD : ((d-M*M:Nat):Int) = (u.z:Int)*t := by
    rw [Int.natCast_sub hdM,Int.natCast_mul,hM]
    exact he
  have hZ : (Z:Int)=t := by
    change (((d-M*M)/u.z:Nat):Int) = _
    rw [Int.natCast_ediv,hD,Int.mul_comm,Int.mul_ediv_cancel]
    have hz := hf.1
    omega
  refine ⟨hmul,hMN,by omega,by omega,?_⟩
  apply Int.ofNat_inj.mp
  simp only [Int.natCast_mul]
  rw [hD,hZ]

theorem floorAtNext (d a0 : Nat) (u : State) (h : floorBound d a0)
    (hf : floorInv d a0 u) : floorInv d a0 (next d a0 u) := by
  obtain ⟨_,hm,hz,hzb,he⟩ := floorExact d a0 u h hf
  let v := next d a0 u
  change floorInv d a0 v
  have hEq : v.a=(a0+v.m)/v.z := rfl
  have ha : 1 ≤ v.a := by rw [hEq]; apply (Nat.le_div_iff_mul_le hz).2; simpa
  have hLo : v.a*v.z ≤ a0+v.m := by rw [hEq]; exact Nat.div_mul_le_self _ _
  have hHi : a0+v.m < (v.a+1)*v.z := by
    apply (Nat.div_lt_iff_lt_mul hz).1
    rw [← hEq]
    omega
  refine ⟨hz,hm,hzb,ha,hLo,hHi,?_⟩
  exact ⟨u.z,by simpa [Nat.mul_comm] using he⟩

theorem floorInvariant (d a0 n : Nat) (h : floorBound d a0) :
    floorInv d a0 (state d a0 n) := by
  induction n with
  | zero => exact floorAtZero d a0 h
  | succ n ih => exact floorAtNext d a0 (state d a0 n) h ih

def posInv (u : State) : Prop :=
  0 < u.p ∧ 0 < u.q ∧ 0 < u.r ∧ u.s ≤ u.q ∧
  ((u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)=1 ∨
   (u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)= -1)

theorem posInvariant (d a0 n : Nat) (h : floorBound d a0) :
    posInv (state d a0 n) := by
  induction n with
  | zero =>
    have ha : 0 < a0 := by
      by_cases h0 : a0=0
      · simp [floorBound,h0] at h; omega
      · omega
    simp [posInv,start,state,ha]
  | succ n ih =>
    let u := state d a0 n
    let v := state d a0 (n+1)
    have ha := (floorInvariant d a0 (n+1) h).2.2.2.1
    change 1 ≤ v.a at ha
    change posInv u at ih
    obtain ⟨hp,hq,hr,hs,hdet⟩ := ih
    change posInv v
    have hp' : v.p = v.a*u.p+u.r := rfl
    have hq' : v.q = v.a*u.q+u.s := rfl
    have hr' : v.r = u.p := rfl
    have hs' : v.s = u.q := rfl
    have h1 := Nat.mul_pos (show 0 < v.a by omega) hp
    have h2 := Nat.mul_pos (show 0 < v.a by omega) hq
    have h3 := Nat.mul_le_mul_right u.q ha
    simp at h3
    have e : (v.p:Int)*(v.s:Int)-(v.r:Int)*(v.q:Int) =
      -((u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)) := by
      rw [hp',hq',hr',hs']
      simp only [Int.natCast_add,Int.natCast_mul]
      grind only
    refine ⟨by omega,by omega,by omega,by omega,?_⟩
    rcases hdet with hd|hd <;> omega

def tailInv (d a0 : Nat) (u : State) : Prop :=
  ((next d a0 u).m:Int)*(u.p:Int)-(d:Int)*(u.q:Int)= -((next d a0 u).z:Int)*(u.r:Int) ∧
  (u.p:Int)-((next d a0 u).m:Int)*(u.q:Int)=((next d a0 u).z:Int)*(u.s:Int)

theorem tailInvariant (d a0 n : Nat) (h : floorBound d a0) :
    tailInv d a0 (state d a0 n) := by
  induction n with
  | zero =>
    have hd : a0*a0 ≤ d := by have hh:=h.1; omega
    simp [tailInv,next,start,state,Int.natCast_sub hd,Int.natCast_mul]
    omega
  | succ n ih =>
    let u := state d a0 n
    let v := state d a0 (n+1)
    let w := state d a0 (n+2)
    have hfv := floorInvariant d a0 (n+1) h
    change floorInv d a0 v at hfv
    obtain ⟨hm,hmhi,hz,hzhi,he⟩ := floorExact d a0 v h hfv
    change w.m ≤ a0 at hmhi
    change d-w.m*w.m=v.z*w.z at he
    have hM2 := Nat.mul_self_le_mul_self hmhi
    have hdM : w.m*w.m ≤ d := by have hh:=h.1; omega
    have hMI : (w.m:Int)=(v.z:Int)*(v.a:Int)-(v.m:Int) := by
      change (((v.z*v.a-v.m):Nat):Int)=_
      rw [Int.natCast_sub hm,Int.natCast_mul]
    have heI : (d:Int)-(w.m:Int)*(w.m:Int)=(v.z:Int)*(w.z:Int) := by
      have hi := congrArg Int.ofNat he
      simpa [Int.natCast_sub hdM,Int.natCast_mul] using hi
    change tailInv d a0 u at ih
    obtain ⟨h1,h2⟩ := ih
    have hzv : (v.z:Int) ≠ 0 := by have hh := hfv.1; omega
    have he' := tailStep d v.m v.z v.a w.m w.z u.p u.q u.r u.s hzv hMI heI h1 h2
    change tailInv d a0 v
    unfold tailInv
    change (w.m:Int)*(v.p:Int)-(d:Int)*(v.q:Int)= -((w.z:Int))*(u.p:Int) ∧
      (v.p:Int)-(w.m:Int)*(v.q:Int)=(w.z:Int)*(u.q:Int)
    simpa only [v, state, next,Int.natCast_add,Int.natCast_mul] using he'

theorem loopInvariant (d a0 n : Nat) (h : floorBound d a0) :
    invariant d a0 (state d a0 n) := by
  obtain ⟨a,b,c,e,f,g,i⟩ := floorInvariant d a0 n h
  obtain ⟨j,k,l,m,o⟩ := posInvariant d a0 n h
  obtain ⟨p,q⟩ := tailInvariant d a0 n h
  exact ⟨a,b,c,e,f,g,i,j,k,l,m,o,p,q⟩

theorem qMono (d a0 i j : Nat) (h : floorBound d a0) (hij : i ≤ j) :
    (state d a0 i).q ≤ (state d a0 j).q := by
  have hs (k : Nat) : (state d a0 k).q ≤ (state d a0 (k+1)).q := by
    have inv := loopInvariant d a0 (k+1) h
    have ha : 1 ≤ (state d a0 (k+1)).a := inv.2.2.2.1
    simp only [state, next] at ha ⊢
    have hh := Nat.mul_le_mul_right (state d a0 k).q ha
    simp at hh
    omega
  induction j with
  | zero =>
    have he : i=0 := by omega
    simp [he]
  | succ j ih =>
    by_cases he : i=j+1
    · simp [he]
    · exact Nat.le_trans (ih (by omega)) (hs j)
-- Direct rational comparison route: the case of a lower convergent
-- below sqrt(d) uses the norm of the sum, not an ordered quadratic ring.
theorem belowSum (d x y p q : Int)
    (hd : 0 < d) (hx : 0 < x) (hp : 0 < p)
    (hq : 0 < q) (hy : q ≤ y)
    (he : x*x=d*y*y+1) (hn : p*p<d*q*q) :
    (x+p)*(x+p)<d*(y+q)*(y+q) := by
  have hq2 : q*q ≤ y*y := by
    exact Int.mul_self_le_mul_self (by omega) hy
  have hy2 : 0 < y := by omega
  have hdy : 0 < d*y*y := Int.mul_pos (Int.mul_pos hd hy2) hy2
  have hdyq : 0 < d*y*q := Int.mul_pos (Int.mul_pos hd hy2) hq
  have hmul := Int.mul_le_mul_of_nonneg_left hq2 (by omega : 0 ≤ d)
  have hab : d*q*q ≤ d*y*y := by simpa [Int.mul_assoc] using hmul
  have hm := Int.mul_le_mul_of_nonneg_left (show p*p ≤ d*q*q-1 by omega)
    (show 0 ≤ x*x by omega)
  have e1 : x*x*(d*q*q-1) = (d*y*q)*(d*y*q) + d*q*q-d*y*y-1 := by grind only
  have e2 : x*x*(p*p) = (x*p)*(x*p) := by grind only
  rw [e1,e2] at hm
  have hprod : (x*p)*(x*p) < (d*y*q)*(d*y*q) := by omega
  have hpq : x*p < d*y*q := by
    apply Int.lt_of_not_ge
    intro h
    have hl := Int.mul_self_le_mul_self (by omega : 0 ≤ d*y*q) h
    omega
  have e3 : (x+p)*(x+p) = x*x+p*p+2*(x*p) := by grind only
  have e4 : d*(y+q)*(y+q) = d*y*y+d*q*q+2*(d*y*q) := by grind only
  omega

theorem sqCompare (a b : Int) (hb : 0 ≤ b) (h : a*a < b*b) : a < b := by
  apply Int.lt_of_not_ge
  intro ha
  have hh := Int.mul_self_le_mul_self hb ha
  omega

theorem ratioLt (d p q P Q : Int)
    (hp : 0 ≤ p) (hq : 0 < q) (hP : 0 ≤ P) (hQ : 0 < Q)
    (hl : p*p < d*q*q) (hr : d*Q*Q ≤ P*P) :
    p*Q < P*q := by
  have h1 := Int.mul_lt_mul_of_pos_right hl (Int.mul_pos hQ hQ)
  have h2 := Int.mul_le_mul_of_nonneg_right hr (Int.mul_nonneg (by omega : 0 ≤ q) (by omega : 0 ≤ q))
  have e1 : p*p*(Q*Q) = (p*Q)*(p*Q) := by grind only
  have e2 : P*P*(q*q) = (P*q)*(P*q) := by grind only
  have e3 : d*q*q*(Q*Q) = d*Q*Q*(q*q) := by grind only
  rw [e1,e3] at h1
  rw [e2] at h2
  exact sqCompare _ _ (Int.mul_nonneg hP (by omega)) (by omega)

theorem aboveRatio (d x y p q : Int)
    (hd : 0 < d) (hx : 0 ≤ x) (hp : 0 ≤ p)
    (hq : 0 < q) (hy : q ≤ y)
    (he : x*x=d*y*y+1) (hn : d*q*q<p*p) :
    x*q ≤ p*y := by
  have hq2 := Int.mul_self_le_mul_self (by omega : 0 ≤ q) hy
  have hm := Int.mul_le_mul_of_nonneg_right (show d*q*q+1 ≤ p*p by omega)
    (Int.mul_nonneg (by omega : 0 ≤ y) (by omega : 0 ≤ y))
  have e1 : (d*q*q+1)*(y*y) = x*x*(q*q) + y*y-q*q := by grind only
  have e2 : x*x*(q*q) = (x*q)*(x*q) := by grind only
  have e3 : p*p*(y*y) = (p*y)*(p*y) := by grind only
  rw [e1,e2,e3] at hm
  apply Int.le_of_not_gt
  intro hh
  have hbad := Int.mul_self_lt_mul_self (Int.mul_nonneg hp (by omega : 0 ≤ y)) hh
  omega

theorem betweenBelow (d x y p q P Q A B : Int)
    (hd : 0 < d) (hx : 0 < x) (hp : 0 < p) (hP : 0 < P)
    (hq : 0 < q) (hy : q ≤ y) (hY : y<Q)
    (he : x*x=d*y*y+1) (hrx : x=A*p+B*P) (hry : y=A*q+B*Q)
    (hl : p*p<d*q*q) (hr : d*Q*Q<P*P) : B=0 := by
  have hd1 := ratioLt d p q x y (by omega) hq (by omega) (by omega) hl (by omega)
  have hd2 := ratioLt d p q P Q (by omega) hq (by omega) (by omega) hl (by omega)
  have e1 : x*q-p*y = B*(P*q-p*Q) := by grind only
  have hB : 0<B := by
    apply Int.lt_of_not_ge; intro hh
    have hbad := Int.mul_nonpos_of_nonpos_of_nonneg hh (by omega : 0 ≤ P*q-p*Q)
    omega
  have hA : A<0 := by
    apply Int.lt_of_not_ge; intro hh
    have h1 := Int.mul_nonneg hh (by omega : 0 ≤ q)
    have h2 := Int.mul_nonneg (show 0 ≤ B-1 by omega) (by omega : 0 ≤ Q)
    have e2 : (B-1)*Q=B*Q-Q := by grind only
    omega
  have hsum := belowSum d x y p q hd hx hp hq hy he hl
  have hratio := ratioLt d (x+p) (y+q) P Q (by omega) (by omega) (by omega) (by omega) hsum (by omega)
  have hprod := Int.mul_nonneg (show 0 ≤ -(A+1) by omega) (show 0 ≤ P*q-p*Q by omega)
  have e3 : (x+p)*Q-P*(y+q) = -(A+1)*(P*q-p*Q) := by grind only
  omega

theorem betweenAbove (d x y p q P Q A B : Int)
    (hd : 0 < d) (hx : 0 < x) (hp : 0 < p) (hP : 0 < P)
    (hq : 0 < q) (hy : q ≤ y) (hY : y<Q)
    (he : x*x=d*y*y+1) (hrx : x=A*p+B*P) (hry : y=A*q+B*Q)
    (hl : d*q*q<p*p) (hr : P*P<d*Q*Q) : B=0 := by
  have hxy := aboveRatio d x y p q hd (by omega) (by omega) hq hy he hl
  have hd2 := ratioLt d P Q p q (by omega) (by omega) (by omega) hq hr (by omega)
  have e1 : x*q-p*y = B*(P*q-p*Q) := by grind only
  have hB : 0≤B := by
    apply Int.le_of_not_gt; intro hh
    have hbad := Int.mul_pos (show 0 < -B by omega) (show 0 < p*Q-P*q by omega)
    have e2 : (-B)*(p*Q-P*q) = B*(P*q-p*Q) := by grind only
    omega
  by_cases hb : B=0
  · exact hb
  have hA : A<0 := by
    apply Int.lt_of_not_ge; intro hh
    have h1 := Int.mul_nonneg hh (by omega : 0 ≤ q)
    have h2 := Int.mul_nonneg (show 0 ≤ B-1 by omega) (by omega : 0 ≤ Q)
    have e2 : (B-1)*Q=B*Q-Q := by grind only
    omega
  have hratio := ratioLt d P Q x y (by omega) (by omega) (by omega) (by omega) hr (by omega)
  have hprod := Int.mul_neg_of_neg_of_pos hA (show 0 < p*Q-P*q by omega)
  have e3 : x*Q-P*y=A*(p*Q-P*q) := by grind only
  omega


theorem between (d x y p q P Q A B : Int)
    (hd : 0 < d) (hx : 0 < x) (hp : 0 < p) (hP : 0 < P)
    (hq : 0 < q) (hy : q ≤ y) (hY : y<Q)
    (he : x*x=d*y*y+1) (hrx : x=A*p+B*P) (hry : y=A*q+B*Q)
    (hn : (p*p<d*q*q ∧ d*Q*Q<P*P) ∨ (d*q*q<p*p ∧ P*P<d*Q*Q)) :
    B=0 := by
  rcases hn with ⟨hl,hr⟩ | ⟨hl,hr⟩
  · exact betweenBelow d x y p q P Q A B hd hx hp hP hq hy hY he hrx hry hl hr
  · exact betweenAbove d x y p q P Q A B hd hx hp hP hq hy hY he hrx hry hl hr

theorem qGrowth (d a0 k : Nat) (h : floorBound d a0) :
    k+1 ≤ (state d a0 (k+1)).q := by
  induction k with
  | zero =>
    exact (loopInvariant d a0 1 h).2.2.2.2.2.2.2.2.1
  | succ k ih =>
    have hInv := loopInvariant d a0 (k+2) h
    have ha : 1 ≤ (state d a0 (k+2)).a := hInv.2.2.2.1
    have hs : 0 < (state d a0 (k+1)).s := by
      simp only [state, next]
      exact (loopInvariant d a0 k h).2.2.2.2.2.2.2.2.1
    change k+1+1 ≤ (state d a0 (k+2)).a*(state d a0 (k+1)).q+(state d a0 (k+1)).s
    have hh := Nat.mul_le_mul_right (state d a0 (k+1)).q ha
    simp at hh
    omega

theorem crossing (d a0 Y : Nat) (hy : 0 < Y)
    (j : Nat) (hj : Y < (state d a0 j).q) :
    ∃ i, (state d a0 i).q ≤ Y ∧ Y < (state d a0 (i+1)).q := by
  induction j with
  | zero => simp [state, start] at hj; omega
  | succ j ih =>
    by_cases h : (state d a0 j).q ≤ Y
    · exact ⟨j,h,hj⟩
    · exact ih (by omega)

theorem normSign (d a0 k : Nat) (h : floorBound d a0) :
    let u := state d a0 k
    (u.p:Int)*(u.p:Int)-(d:Int)*(u.q:Int)*(u.q:Int) =
      ((next d a0 u).z:Int)*((u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)) := by
  intro u
  have hi := loopInvariant d a0 k h
  obtain ⟨_,_,_,_,_,_,_,_,_,_,_,_,h1,h2⟩ := hi
  change ((state d a0 k).p:Int)*((state d a0 k).p:Int)-(d:Int)*((state d a0 k).q:Int)*((state d a0 k).q:Int) = _
  grind only

def norm (d p q : Int) := p*p-d*q*q
def det (p q r s : Int) := p*s-r*q
theorem detStep (a p q r s : Int) :
  det (a*p+r) (a*q+s) p q = -det p q r s := by
  unfold det
  grind
theorem normMul (d a b c e : Int) :
  norm d (a*c+d*b*e) (a*e+b*c) = norm d a b * norm d c e := by
  unfold norm
  grind
theorem floorAdvance (m z a : Int) :
  z*a-(z*a-m)=m := by omega
theorem basisReconstruction (x y p q r s : Int) (h : det p q r s=1) :
  (x*s-y*r)*p+(p*y-q*x)*r=x ∧
  (x*s-y*r)*q+(p*y-q*x)*s=y := by
  unfold det at h
  constructor <;> grind
theorem basisReconstructionNeg (x y p q r s : Int) (h : det p q r s= -1) :
  -(x*s-y*r)*p-(p*y-q*x)*r=x ∧
  -(x*s-y*r)*q-(p*y-q*x)*s=y := by
  unfold det at h
  constructor <;> grind
theorem oppositeCoeffs (A B q Q y : Int) (hq : 0<q) (hQ : q<Q)
    (hy : 0<y) (hyQ : y<Q) (h : y=A*q+B*Q) (hb : B≠0) :
    (A>0 ∧ B<0) ∨ (A<0 ∧ B>0) := by
  by_cases hbp : B>0
  · have hb1 : B≥1 := by omega
    by_cases ha : A≥0
    · have h1 : A*q≥0 := Int.mul_nonneg ha (by omega)
      have h2 : (B-1)*Q≥0 := Int.mul_nonneg (by omega) (by omega)
      exfalso
      grind
    · omega
  · have hbn : B≤ -1 := by omega
    by_cases ha : A≤0
    · have h1 : A*q≤0 := Int.mul_nonpos_of_nonpos_of_nonneg ha (by omega)
      have h2 : B*Q≤0 := Int.mul_nonpos_of_nonpos_of_nonneg (by omega) (by omega)
      omega
    · omega
theorem scalarPell (d x y A p q : Int)
  (hx : x=A*p) (hy : y=A*q) (hn : norm d x y=1) :
  A=1 ∨ A= -1 := by
  have h : A*A*norm d p q=1 := by
    unfold norm at hn ⊢
    grind
  by_cases hn' : A=1 ∨ A= -1
  · exact hn'
  · exfalso
    have ha : A=0 ∨ A≥2 ∨ A≤ -2 := by omega
    rcases ha with ha | ha | ha
    · simp [ha] at h
    · have hb : 0≤(A-2)*(A+2) := Int.mul_nonneg (by omega) (by omega)
      have hs : A*A≥4 := by grind
      by_cases hc : norm d p q ≤ 0
      · have hd : A*A*norm d p q ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos (by omega) hc
        omega
      · have hd : 0≤A*A*(norm d p q-1) := Int.mul_nonneg (by omega) (by omega)
        grind
    · have hb : 0≤(-A-2)*(-A+2) := Int.mul_nonneg (by omega) (by omega)
      have hs : A*A≥4 := by grind
      by_cases hc : norm d p q ≤ 0
      · have hd : A*A*norm d p q ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos (by omega) hc
        omega
      · have hd : 0≤A*A*(norm d p q-1) := Int.mul_nonneg (by omega) (by omega)
        grind
theorem adjacentFacts (d a0 i : Nat) (h : floorBound d a0) :
    let u := state d a0 i
    let v := state d a0 (i+1)
    (((u.p:Int)*(u.p:Int)<(d:Int)*(u.q:Int)*(u.q:Int) ∧
     (d:Int)*(v.q:Int)*(v.q:Int)<(v.p:Int)*(v.p:Int)) ∨
     ((d:Int)*(u.q:Int)*(u.q:Int)<(u.p:Int)*(u.p:Int) ∧
     (v.p:Int)*(v.p:Int)<(d:Int)*(v.q:Int)*(v.q:Int))) ∧
    (det (u.p:Int) (u.q:Int) (v.p:Int) (v.q:Int)=1 ∨
     det (u.p:Int) (u.q:Int) (v.p:Int) (v.q:Int)= -1) := by
  let u := state d a0 i
  let v := state d a0 (i+1)
  have hU := loopInvariant d a0 i h
  have hV := loopInvariant d a0 (i+1) h
  have hW := loopInvariant d a0 (i+2) h
  change invariant d a0 u at hU
  change invariant d a0 v at hV
  have nz : 0 < v.z := hV.1
  have nZ : 0 < (next d a0 v).z := hW.1
  obtain ⟨_,_,_,_,_,_,_,up,uq,_,_,uDet,_,_⟩ := hU
  have eV : (v.p:Int)*(u.q:Int)-(u.p:Int)*(v.q:Int) =
      -((u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)) := by
    change ((next d a0 u).p:Int)*(u.q:Int)-(u.p:Int)*((next d a0 u).q:Int) = _
    simp only [next, Int.natCast_add,Int.natCast_mul]
    grind only
  have eNU := normSign d a0 i h
  have eNV := normSign d a0 (i+1) h
  change (u.p:Int)*(u.p:Int)-(d:Int)*(u.q:Int)*(u.q:Int) = (v.z:Int)*_ at eNU
  change (v.p:Int)*(v.p:Int)-(d:Int)*(v.q:Int)*(v.q:Int) = ((next d a0 v).z:Int)*((v.p:Int)*(u.q:Int)-(u.p:Int)*(v.q:Int)) at eNV
  rw [eV] at eNV
  have hsign : ((u.p:Int)*(u.p:Int)<(d:Int)*(u.q:Int)*(u.q:Int) ∧
     (d:Int)*(v.q:Int)*(v.q:Int)<(v.p:Int)*(v.p:Int)) ∨
     ((d:Int)*(u.q:Int)*(u.q:Int)<(u.p:Int)*(u.p:Int) ∧
     (v.p:Int)*(v.p:Int)<(d:Int)*(v.q:Int)*(v.q:Int)) := by
    rcases uDet with hh|hh <;> rw [hh] at eNU eNV <;> simp at eNU eNV <;> omega
  have hdet : det (u.p:Int) (u.q:Int) (v.p:Int) (v.q:Int)=1 ∨
      det (u.p:Int) (u.q:Int) (v.p:Int) (v.q:Int)= -1 := by
    unfold det
    omega
  exact ⟨hsign,hdet⟩

theorem solutionIndex (d a0 X Y : Nat) (h : floorBound d a0)
    (hy : 0 < Y) (eq : X*X = d*Y*Y+1) :
    ∃ i, (state d a0 i).p = X ∧ (state d a0 i).q = Y := by
  obtain ⟨i, hi, hj⟩ := crossing d a0 Y hy (Y+1) (by have hh := qGrowth d a0 Y h; omega)
  let u := state d a0 i
  let v := state d a0 (i+1)
  have hU := loopInvariant d a0 i h
  have hV := loopInvariant d a0 (i+1) h
  change invariant d a0 u at hU
  change invariant d a0 v at hV
  obtain ⟨_,_,_,_,_,_,_,up,uq,_,_,_,_,_⟩ := hU
  obtain ⟨_,_,_,_,_,_,_,vp,vq,_,_,_,_,_⟩ := hV
  obtain ⟨hsign,hdet⟩ := adjacentFacts d a0 i h
  have hcoeff : ∃ A B : Int, (X:Int)=A*(u.p:Int)+B*(v.p:Int) ∧ (Y:Int)=A*(u.q:Int)+B*(v.q:Int) := by
    rcases hdet with hh|hh
    · obtain ⟨e1,e2⟩ := basisReconstruction X Y u.p u.q v.p v.q hh
      exact ⟨(X:Int)*v.q-(Y:Int)*v.p,(u.p:Int)*Y-(u.q:Int)*X,e1.symm,e2.symm⟩
    · obtain ⟨e1,e2⟩ := basisReconstructionNeg X Y u.p u.q v.p v.q hh
      exact ⟨-((X:Int)*v.q-(Y:Int)*v.p),-((u.p:Int)*Y-(u.q:Int)*X),by grind only,by grind only⟩
  obtain ⟨A,B,hx,hy'⟩ := hcoeff
  have eqI : (X:Int)*(X:Int)=(d:Int)*(Y:Int)*(Y:Int)+1 := by have hh := congrArg Int.ofNat eq; simpa [Int.natCast_add,Int.natCast_mul] using hh
  have hd : 0 < d := by have hh := h.1; omega
  have Xpos : 0 < X := by
    have hn := Nat.mul_pos (Nat.mul_pos hd hy) hy
    by_cases hX : X=0
    · simp [hX] at eq
    · omega
  have hb := between d X Y u.p u.q v.p v.q A B (by omega) (by omega) (by omega) (by omega) (by omega)
    (by exact Int.ofNat_le.mpr hi) (by exact Int.ofNat_lt.mpr hj) eqI hx hy' hsign
  simp [hb] at hx hy'
  have hn : norm d X Y=1 := by unfold norm; omega
  rcases scalarPell d X Y A u.p u.q hx hy' hn with ha|ha
  · simp [ha] at hx hy'
    exact ⟨i, (Int.ofNat_inj.mp hx).symm, (Int.ofNat_inj.mp hy').symm⟩
  · simp [ha] at hy'
    omega
theorem smallest (d a0 n X Y : Nat) (h : floorBound d a0)
    (hn : hit d (state d a0 n))
    (first : ∀ j, j < n → ¬ hit d (state d a0 j))
    (hy : 0 < Y) (eq : X*X = d*Y*Y+1) :
    (state d a0 n).q ≤ Y ∧ (state d a0 n).p ≤ X := by
  obtain ⟨i, hp, hq⟩ := solutionIndex d a0 X Y h hy eq
  have hi : hit d (state d a0 i) := by simp [hit, hp, hq, eq]
  have hni : n ≤ i := by
    apply Nat.le_of_not_lt; intro hn'
    exact first i hn' hi
  have hql := qMono d a0 n i h hni
  rw [hq] at hql
  refine ⟨hql, ?_⟩
  unfold hit at hn
  apply Nat.le_of_not_lt; intro hpl
  have hq2 : (state d a0 n).q*(state d a0 n).q ≤ Y*Y := Nat.mul_le_mul hql hql
  have hq3 := Nat.mul_le_mul_left d hq2
  have hp2 : X*X < (state d a0 n).p*(state d a0 n).p :=
    Nat.mul_self_lt_mul_self hpl
  have hq4 : d*(state d a0 n).q*(state d a0 n).q ≤ d*Y*Y := by
    simpa [Nat.mul_assoc] using hq3
  omega
-- Arithmetic guards of one loop advance; correspondence to a Loom
-- evaluator turn (Passes) is not established by this statement.
theorem advanceGuards (d a0 n : Nat) (h : floorBound d a0) :
    let u := state d a0 n
    let v := next d a0 u
    u.m ≤ u.z*u.a ∧ v.m*v.m < d ∧
    (d-v.m*v.m)%u.z=0 ∧ 0<v.z := by
  intro u v
  obtain ⟨hm,hmhi,hz,hzhi,he⟩ := floorExact d a0 u h (floorInvariant d a0 n h)
  change v.m ≤ a0 at hmhi
  change d-v.m*v.m = u.z*v.z at he
  have hs := Nat.mul_self_le_mul_self hmhi
  have hh := h.1
  refine ⟨hm,by omega,?_,hz⟩
  rw [he]
  simp

theorem hitOfSolution (d a0 X Y : Nat) (h : floorBound d a0)
    (hy : 0 < Y) (eq : X*X=d*Y*Y+1) : ∃ n, hit d (state d a0 n) := by
  obtain ⟨n,hp,hq⟩ := solutionIndex d a0 X Y h hy eq
  exact ⟨n,by simp [hit,hp,hq,eq]⟩

#print axioms loopInvariant
#print axioms advanceGuards
#print axioms solutionIndex
#print axioms smallest
end Pell495

namespace Pell501
open Pell495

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
    rw [if_neg hEven]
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
    exact smallest d a0 i X Y h hfirst.1 hfirst.2 hY hsol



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
      simp only [List.length_cons,List.length_nil, Nat.add_zero]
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
