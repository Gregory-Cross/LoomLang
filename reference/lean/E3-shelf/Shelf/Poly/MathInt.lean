import Init
/-
Polynomials with whole coefficients, as lists from the constant upwards: a factor with rational coefficients gives one with whole coefficients
(Gauss), Eisenstein's test, also after x is replaced by x + 1, and the smaller of two factors with leading coefficient 1. A rational polynomial is written
here as a whole one over one denominator; `Proved.lean` passes from lists of rational numbers to that form. No Loom in this file.
-/
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
set_option linter.unnecessarySimpa false
set_option linter.deprecated false

namespace LoomE3.Poly12.IntList

def consP (a : Int) (as : List Int) : List Int :=
  if as.isEmpty && a==0 then [] else a::as
def addP : List Int → List Int → List Int
  | [],bs => bs
  | as,[] => as
  | a::as,b::bs => consP (a+b) (addP as bs)
def scaleP (b : Int) : List Int → List Int
  | [] => []
  | a::as => if b=0 then [] else (a*b)::scaleP b as
def mulP : List Int → List Int → List Int
  | [],_ => []
  | _,[] => []
  | a::as,b::bs => addP (scaleP a (b::bs)) (consP 0 (mulP as (b::bs)))
def shiftP : List Int → List Int
  | [] => []
  | a::as => addP (consP a []) (mulP [1,1] (shiftP as))

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList

/-- Zero padding is extensional, never a new leading coefficient. -/
def coeffZ : List Int → Nat → Int
  | [],_ => 0
  | a::_,0 => a
  | _::as,n+1 => coeffZ as n

theorem coeff_consP (a : Int) (as : List Int) (i : Nat) :
    coeffZ (consP a as) i = coeffZ (a::as) i := by
  cases as with
  | nil => by_cases h:a=0 <;> cases i <;> simp [consP,h,coeffZ]
  | cons b bs => rfl

theorem coeff_addP (a b : List Int) (i : Nat) :
    coeffZ (addP a b) i = coeffZ a i + coeffZ b i := by
  induction a generalizing b i with
  | nil => simp [addP,coeffZ]
  | cons x xs ih =>
    cases b with
    | nil => simp [addP,coeffZ]
    | cons y ys =>
      rw [addP,coeff_consP]
      cases i <;> simp [coeffZ,ih]

theorem coeff_scaleP (b : Int) (a : List Int) (i : Nat) :
    coeffZ (scaleP b a) i = coeffZ a i * b := by
  induction a generalizing i with
  | nil => simp [scaleP,coeffZ]
  | cons x xs ih =>
    by_cases h : b=0
    · simp [scaleP,h,coeffZ]
    · cases i <;> simp [scaleP,h,coeffZ,ih]

def convZ : List Int → List Int → Nat → Int
  | [],_,_ => 0
  | a::as,b,0 => a*coeffZ b 0
  | a::as,b,i+1 => a*coeffZ b (i+1)+convZ as b i

theorem convZ_nil (a : List Int) (i : Nat) : convZ a [] i=0 := by
  induction a generalizing i with
  | nil => rfl
  | cons c cs ih => cases i <;> simp [convZ,coeffZ,ih]

theorem coeff_mulP (a b : List Int) (i : Nat) :
    coeffZ (mulP a b) i=convZ a b i := by
  induction a generalizing b i with
  | nil => rfl
  | cons c cs ih =>
    cases b with
    | nil => simp [mulP,coeffZ,convZ_nil]
    | cons d ds =>
      rw [mulP,coeff_addP,coeff_scaleP,coeff_consP]
      cases i <;> simp [coeffZ,convZ,ih,Int.mul_comm]

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.MathGauss

def coeff : List Int → Nat → Int
  | [],_ => 0
  | a::_,0 => a
  | _::as,n+1 => coeff as n

def conv : List Int → List Int → Nat → Int
  | [],_,_ => 0
  | a::as,b,0 => a*coeff b 0
  | a::as,b,i+1 => a*coeff b (i+1)+conv as b i

def Degree (a : List Int) (m : Nat) : Prop :=
  coeff a m ≠ 0 ∧ ∀ i, m < i → coeff a i = 0

def Prime (p : Nat) : Prop := 2 ≤ p ∧ ∀ d : Nat, d ∣ p → d = 1 ∨ d = p

theorem prime_dvd_mul {p : Nat} (hp : Prime p) {a b : Int} (h : (p:Int) ∣ a*b) :
    (p:Int) ∣ a ∨ (p:Int) ∣ b := by
  have hh : Int.gcd (p:Int) a ∣ p := by
    simpa using Int.gcd_dvd_natAbs_left (p:Int) a
  rcases hp.2 _ hh with h1|h2
  · right
    have h3 := (Int.dvd_gcd_mul_iff_dvd_mul (k := (p:Int)) (n:=a) (m:=b)).2 h
    simpa [h1] using h3
  · left
    simpa [h2] using Int.gcd_dvd_right (p:Int) a

theorem prime_factor (n : Nat) (hn : 2 ≤ n) :
    ∃ p, Prime p ∧ p ∣ n := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases hp : Prime n
    · exact ⟨n,hp,Nat.dvd_refl n⟩
    · have ht : ∃ d : Nat, d ∣ n ∧ d ≠ 1 ∧ d ≠ n := by
        classical
        apply Classical.byContradiction
        intro h
        apply hp
        refine ⟨hn,?_⟩
        intro d hd
        by_cases he : d=1
        · exact Or.inl he
        · right
          apply Classical.byContradiction
          intro hne
          exact h ⟨d,hd,he,hne⟩
      obtain ⟨d,hd,h1,h2⟩ := ht
      have hpos : 0 < d := by
        cases d with
        | zero => simp at hd; omega
        | succ d => omega
      have hdn := Nat.le_of_dvd (by omega : 0<n) hd
      obtain ⟨p,hp,hpdiv⟩ := ih d (by omega) (by omega)
      exact ⟨p,hp,Nat.dvd_trans hpdiv hd⟩

theorem dvd_conv_low {p : Int} (a b : List Int) (i : Nat)
    (hb : ∀ j, j ≤ i → p ∣ coeff b j) : p ∣ conv a b i := by
  induction a generalizing i with
  | nil => simp [conv]
  | cons a as ih =>
    cases i with
    | zero => exact Int.dvd_mul_of_dvd_right (b:=a) (hb 0 (by omega))
    | succ i =>
      exact Int.dvd_add (Int.dvd_mul_of_dvd_right (b:=a) (hb (i+1) (by omega)))
        (ih i (fun j hj => hb j (by omega)))

theorem no_zero_mod {p : Nat} (hp : Prime p) (a b : List Int)
    (h : ∀ i, (p:Int) ∣ conv a b i) :
    (∀ i, (p:Int) ∣ coeff a i) ∨ (∀ i, (p:Int) ∣ coeff b i) := by
  induction a with
  | nil => exact Or.inl (by simp [coeff])
  | cons a as ih =>
    by_cases ha : (p:Int) ∣ a
    · have h' : ∀ i, (p:Int) ∣ conv as b i := by
        intro i
        have h1 := h (i+1)
        change (p:Int) ∣ a*coeff b (i+1)+conv as b i at h1
        have hd := Int.dvd_mul_of_dvd_left (c:=coeff b (i+1)) ha
        have ht := Int.dvd_sub h1 hd
        have hs : a*coeff b (i+1)+conv as b i-a*coeff b (i+1)=conv as b i := by omega
        rw [hs] at ht
        exact ht
      rcases ih h' with h1|h2
      · exact Or.inl (fun i => by cases i <;> simp [coeff,ha,h1])
      · exact Or.inr h2
    · right
      intro i
      induction i using Nat.strongRecOn with
      | ind i hi =>
        apply (prime_dvd_mul hp (a:=a) (b:=coeff b i) ?_).resolve_left ha
        cases i with
        | zero => exact h 0
        | succ i =>
          have h1 := h (i+1)
          change (p:Int) ∣ a*coeff b (i+1)+conv as b i at h1
          have ht := dvd_conv_low as b i (fun j hj => hi j (by omega))
          have hu := Int.dvd_sub h1 ht
          simpa using hu

theorem coeff_map (f : Int → Int) (h : f 0 = 0) (as : List Int) (i : Nat) :
    coeff (as.map f) i = f (coeff as i) := by
  induction as generalizing i with
  | nil => simp [coeff,h]
  | cons a as ih => cases i <;> simp [coeff,ih]

theorem dvd_all_divide {p : Int} (a : List Int)
    (h : ∀ i, p ∣ coeff a i) :
    ∃ a' : List Int, a'.length=a.length ∧ ∀ i, coeff a i=p*coeff a' i := by
  refine ⟨a.map (fun x=>x/p),by simp,?_⟩
  intro i
  rw [coeff_map (fun x=>x/p) (by simp)]
  have hd := Int.ediv_mul_cancel (h i)
  simpa [Int.mul_comm] using hd.symm

theorem conv_scale_left {p : Int} {a a' : List Int} (b : List Int)
    (h : ∀ i, coeff a i=p*coeff a' i) : ∀ i, conv a b i=p*conv a' b i := by
  induction a generalizing a' with
  | nil =>
    induction a' with
    | nil => simp [conv]
    | cons x xs ih =>
      intro i
      have h0 := h 0
      change 0=p*x at h0
      have hh : ∀ i, coeff [] i=p*coeff xs i := fun j => h (j+1)
      cases i with
      | zero => simp [conv,← Int.mul_assoc,← h0]
      | succ i =>
        rw [conv,conv,Int.mul_add,← Int.mul_assoc,← h0,← ih hh i]
        simp [conv]
  | cons a as ih =>
    cases a' with
    | nil =>
      intro i
      have h0 := h 0
      change a=p*0 at h0
      have hh : ∀ i, coeff as i=p*coeff [] i := fun j=> h (j+1)
      cases i <;> simp [conv,h0,ih hh]
    | cons a' as' =>
      intro i
      have h0 := h 0
      change a=p*a' at h0
      have hh : ∀ i, coeff as i=p*coeff as' i := fun j=> h (j+1)
      cases i
      · simp [conv,h0,Int.mul_assoc]
      · simp [conv,h0,ih hh,Int.mul_add,Int.mul_assoc]

theorem conv_scale_right {p : Int} {b b' : List Int} (a : List Int)
    (h : ∀ i, coeff b i=p*coeff b' i) : ∀ i, conv a b i=p*conv a b' i := by
  induction a with
  | nil => simp [conv]
  | cons a as ih =>
    intro i
    cases i <;> simp [conv,h,ih,Int.mul_add,Int.mul_left_comm]

theorem degree_div {p : Int} {a a' : List Int} {m : Nat}
    (ha : Degree a m) (h : ∀ i, coeff a i=p*coeff a' i) (hp : p≠0) : Degree a' m := by
  refine ⟨?_,?_⟩
  · intro hz
    exact ha.1 (by rw [h,hz]; simp)
  · intro i hi
    have hz := ha.2 i hi
    rw [h] at hz
    exact (Int.mul_eq_zero.mp hz).resolve_left hp

theorem degree_coeff_ge {a b : List Int} {m n : Nat}
    (ha : Degree a m) (hb : Degree b n) :
    (∀ i, m+n<i → conv a b i=0) ∧ conv a b (m+n)=coeff a m*coeff b n := by
  induction a generalizing m with
  | nil => exact False.elim (ha.1 (by rfl))
  | cons a as ih =>
    cases m with
    | zero =>
      have ht : ∀ i, coeff as i=0 := fun i => ha.2 (i+1) (by omega)
      have hzero : ∀ i, conv as b i=0 := by
        have hs : ∀ i, coeff as i=(0:Int)*coeff [] i := by simp [ht]
        intro i
        simpa [conv] using conv_scale_left b hs i
      refine ⟨?_,?_⟩
      · intro i hi; cases i with
        | zero => omega
        | succ i => simp [conv,hzero,hb.2 (i+1) (by omega)]
      · cases n <;> simp [conv,coeff,hzero]
    | succ m =>
      have hat : Degree as m := ⟨ha.1,fun i hi=>ha.2 (i+1) (by omega)⟩
      obtain ⟨hh,he⟩ := ih hat
      refine ⟨?_,?_⟩
      · intro i hi
        cases i with
        | zero => omega
        | succ i => simp [conv,hb.2 (i+1) (by omega),hh i (by omega)]
      · rw [show m+1+n=m+n+1 by omega,conv,hb.2 _ (by omega),he]
        simp [coeff]

theorem least_nondiv {p : Int} (a : List Int) (m : Nat)
    (h : ∃ i ≤ m, ¬ p∣coeff a i) :
    ∃ i ≤ m, (¬ p∣coeff a i) ∧ ∀ j, j<i → p∣coeff a j := by
  induction m with
  | zero =>
    obtain ⟨i,hi,hn⟩:=h
    have he:i=0:=by omega
    subst i
    exact ⟨0,by omega,hn,fun j hj=>False.elim (by omega)⟩
  | succ m ih =>
    classical
    by_cases hh : ∃ i ≤ m, ¬p∣coeff a i
    · obtain ⟨i,hi,hn,hl⟩ := ih hh
      exact ⟨i,by omega,hn,hl⟩
    · have hlow : ∀ j, j≤m → p∣coeff a j := by
        intro j hj
        apply Classical.byContradiction
        intro hn
        exact hh ⟨j,hj,hn⟩
      obtain ⟨i,hi,hn⟩:=h
      have he:i=m+1 := by
        apply Classical.byContradiction
        intro hne
        exact hn (hlow i (by omega))
      subst i
      exact ⟨m+1,by omega,hn,fun j hj=>hlow j (by omega)⟩

theorem first_conv {p : Int} (a b : List Int) (i j : Nat)
    (ha : ∀ k, k<i → p∣coeff a k) (hb : ∀ k, k<j → p∣coeff b k) :
    p ∣ conv a b (i+j) - coeff a i*coeff b j := by
  induction a generalizing i with
  | nil => simp [conv,coeff]
  | cons a as ih =>
    cases i with
    | zero =>
      cases j with
      | zero => simp [conv,coeff]
      | succ j =>
        rw [Nat.zero_add]
        change p ∣ a*coeff b (j+1)+conv as b j-a*coeff b (j+1)
        have he : a*coeff b (j+1)+conv as b j-a*coeff b (j+1)=conv as b j := by omega
        rw [he]
        exact dvd_conv_low as b j (fun k hk=>hb k (by omega))
    | succ i =>
      have h0 : p∣a := ha 0 (by omega)
      have hrest : ∀ k,k<i → p∣coeff as k := fun k hk=>ha (k+1) (by omega)
      rw [show i+1+j=i+j+1 by omega,conv,coeff,Int.add_sub_assoc]
      exact Int.dvd_add (Int.dvd_mul_of_dvd_left (c:=coeff b (i+j+1)) h0) (ih i hrest)

def IntegralFactor (f : List Int) : Prop :=
  ∃ a b : List Int, ∃ m n : Nat, 0<m ∧ 0<n ∧ Degree a m ∧ Degree b n ∧
    coeff a m=1 ∧ coeff b n=1 ∧ ∀ i, conv a b i=coeff f i

def RationalFactor (f : List Int) : Prop :=
  ∃ a b : List Int, ∃ m n d e : Nat, 0<m ∧ 0<n ∧ 0<d ∧ 0<e ∧
    Degree a m ∧ Degree b n ∧ ∀ i, conv a b i=(d:Int)*(e:Int)*coeff f i

def IrreducibleQ (f : List Int) : Prop := ¬ RationalFactor f

theorem degree_unique {a : List Int} {m n : Nat} (ha : Degree a m) (hb : Degree a n) : m=n := by
  apply Classical.byContradiction
  intro he
  by_cases h : m<n
  · exact hb.1 (ha.2 n h)
  · exact ha.1 (hb.2 m (by omega))

theorem divide_cancel {p x y : Int} (hp : p≠0) (h : p*x=p*y) : x=y :=
  Int.eq_of_mul_eq_mul_left hp h

theorem descent (f : List Int) (m n : Nat) (hm : 0<m) (hn : 0<n)
    (d e : Nat) (hd : 0<d) (he : 0<e) (a b : List Int)
    (ha : Degree a m) (hb : Degree b n)
    (hda : coeff a m=(d:Int)) (heb : coeff b n=(e:Int))
    (h : ∀ i, conv a b i=(d:Int)*(e:Int)*coeff f i) : IntegralFactor f := by
  -- recurse on d+e; dividing out a common prime of either numerator and its own leading denominator decreases it.
  by_cases hde : d=1 ∧ e=1
  · refine ⟨a,b,m,n,hm,hn,ha,hb,by simp [hda,hde.1],by simp [heb,hde.2],?_⟩
    intro i; simpa [hde.1,hde.2] using h i
  have hx : 2≤d ∨ 2≤e := by omega
  obtain ⟨p,hp,hpde⟩ : ∃ p, Prime p ∧ p ∣ d*e := by
    rcases hx with hd2|he2
    · obtain ⟨p,hp,hpd⟩:=prime_factor d hd2
      exact ⟨p,hp,Nat.dvd_mul_right_of_dvd hpd e⟩
    · obtain ⟨p,hp,hpe⟩:=prime_factor e he2
      exact ⟨p,hp,Nat.dvd_mul_left_of_dvd hpe d⟩
  have hpos : (p:Int) ≠ 0 := by have :=hp.1; omega
  have hcast : (p:Int) ∣ (d:Int)*(e:Int) := by
    exact_mod_cast hpde
  have hdvd : ∀ i,(p:Int) ∣ conv a b i := by
    intro i; rw [h]; exact Int.dvd_mul_of_dvd_left hcast
  rcases no_zero_mod hp a b hdvd with halla|hallb
  · have hpd : p ∣ d := Int.natCast_dvd_natCast.mp (by simpa [hda] using halla m)
    obtain ⟨d',hd'⟩ := hpd
    have hd'pos : 0<d' := by
      by_cases hz:d'=0
      · simp [hd',hz] at hd
      · omega
    have hsmall : d'<d := by
      have hh : p*d' ≥ 2*d' := Nat.mul_le_mul_right d' hp.1
      omega
    obtain ⟨a',_,hdiv⟩:=dvd_all_divide a halla
    have ha' := degree_div ha hdiv hpos
    have hlead : coeff a' m=(d':Int) := by
      apply divide_cancel hpos
      calc
        (p:Int)*coeff a' m=coeff a m := (hdiv m).symm
        _=(d:Int) := hda
        _=(p:Int)*(d':Int) := by exact_mod_cast hd'
    have heq : ∀ i, conv a' b i=(d':Int)*(e:Int)*coeff f i := by
      intro i
      apply divide_cancel hpos
      calc
        (p:Int)*conv a' b i=conv a b i := (conv_scale_left b hdiv i).symm
        _=(d:Int)*(e:Int)*coeff f i := h i
        _=(p:Int)*((d':Int)*(e:Int)*coeff f i) := by
          have hcast' : (d:Int)=(p:Int)*(d':Int) := by exact_mod_cast hd'
          rw [hcast']; ac_rfl
    exact descent f m n hm hn d' e hd'pos he a' b ha' hb hlead heb heq
  · have hpe : p ∣ e := Int.natCast_dvd_natCast.mp (by simpa [heb] using hallb n)
    obtain ⟨e',he'⟩ := hpe
    have he'pos : 0<e' := by
      by_cases hz:e'=0
      · simp [he',hz] at he
      · omega
    have hsmall : e'<e := by
      have hh : p*e' ≥ 2*e' := Nat.mul_le_mul_right e' hp.1
      omega
    obtain ⟨b',_,hdiv⟩:=dvd_all_divide b hallb
    have hb' := degree_div hb hdiv hpos
    have hlead : coeff b' n=(e':Int) := by
      apply divide_cancel hpos
      calc
        (p:Int)*coeff b' n=coeff b n := (hdiv n).symm
        _=(e:Int) := heb
        _=(p:Int)*(e':Int) := by exact_mod_cast he'
    have heq : ∀ i, conv a b' i=(d:Int)*(e':Int)*coeff f i := by
      intro i
      apply divide_cancel hpos
      calc
        (p:Int)*conv a b' i=conv a b i := (conv_scale_right a hdiv i).symm
        _=(d:Int)*(e:Int)*coeff f i := h i
        _=(p:Int)*((d:Int)*(e':Int)*coeff f i) := by
          have hcast' : (e:Int)=(p:Int)*(e':Int) := by exact_mod_cast he'
          rw [hcast']; ac_rfl
    exact descent f m n hm hn d e' hd he'pos a b' ha hb' hda hlead heq
termination_by d+e
decreasing_by all_goals omega

/-- If the product is monic, arbitrary rational numerators can be normalized to leading
    denominators. Actual positive degrees, not list length, are required. -/
theorem gauss {f : List Int} {N : Nat} (hf : Degree f N) (hf1 : coeff f N=1)
    (hr : RationalFactor f) : IntegralFactor f := by
  obtain ⟨a,b,m,n,d,e,hm,hn,hd,he,ha,hb,h⟩:=hr
  obtain ⟨hz,ht⟩:=degree_coeff_ge ha hb
  have hden : (d:Int)*(e:Int)≠0 := by
    intro h0
    rcases Int.mul_eq_zero.mp h0 with h0|h0 <;> omega
  have hmnd : Degree f (m+n) := by
    refine ⟨?_,?_⟩
    · intro hh
      have hpr := h (m+n)
      rw [ht,hh,Int.mul_zero] at hpr
      exact (Int.mul_eq_zero.mp hpr).elim ha.1 hb.1
    · intro i hi
      have hpr := h i
      rw [hz i hi] at hpr
      exact (Int.mul_eq_zero.mp hpr.symm).resolve_left hden
  have hmn : m+n=N := degree_unique hmnd hf
  have htop : coeff a m*coeff b n=(d:Int)*(e:Int) := by
    rw [←ht,h,hmn,hf1,Int.mul_one]
  have htoppos : 0<coeff a m*coeff b n := by
    rw [htop]; exact Int.mul_pos (by omega) (by omega)
  have hsign : (0<coeff a m ∧ 0<coeff b n) ∨ (coeff a m<0 ∧ coeff b n<0) := by
    by_cases hs : 0<coeff a m
    · left
      refine ⟨hs,?_⟩
      by_cases hsb : 0<coeff b n
      · exact hsb
      · have hbneg : coeff b n<0 := by have :=hb.1; omega
        have hneg := Int.mul_neg_of_pos_of_neg hs hbneg
        omega
    · right
      have hsa : coeff a m<0 := by have :=ha.1; omega
      refine ⟨hsa,?_⟩
      by_cases hsb : coeff b n<0
      · exact hsb
      · have hbpos : 0<coeff b n := by have :=hb.1; omega
        have hneg := Int.mul_neg_of_neg_of_pos hsa hbpos
        omega
  rcases hsign with ⟨hpa,hpb⟩|⟨hna,hnb⟩
  · have haeq : (coeff a m).natAbs = (coeff a m).natAbs := rfl
    have hda : coeff a m=((coeff a m).natAbs:Int) := (Int.natAbs_of_nonneg (by omega)).symm
    have heb : coeff b n=((coeff b n).natAbs:Int) := (Int.natAbs_of_nonneg (by omega)).symm
    have h' : ∀ i, conv a b i=((coeff a m).natAbs:Int)*((coeff b n).natAbs:Int)*coeff f i := by
      intro i; rw [←hda,←heb,htop,h]
    exact descent f m n hm hn _ _ (Int.natAbs_pos.mpr ha.1) (Int.natAbs_pos.mpr hb.1) a b ha hb hda heb h'
  · let a' := a.map (fun x=> -x)
    let b' := b.map (fun x=> -x)
    have hsa : ∀ i,coeff a i=(-1:Int)*coeff a' i := by
      intro i; simp [a',coeff_map (fun x=> -x) (by simp)]
    have hsb : ∀ i,coeff b i=(-1:Int)*coeff b' i := by
      intro i; simp [b',coeff_map (fun x=> -x) (by simp)]
    have ha' := degree_div ha hsa (by decide)
    have hb' := degree_div hb hsb (by decide)
    have hpa : 0<coeff a' m := by have hh:=hsa m; simp at hh; omega
    have hpb : 0<coeff b' n := by have hh:=hsb n; simp at hh; omega
    have hda : coeff a' m=((coeff a' m).natAbs:Int) := (Int.natAbs_of_nonneg (by omega)).symm
    have heb : coeff b' n=((coeff b' n).natAbs:Int) := (Int.natAbs_of_nonneg (by omega)).symm
    have htop' : coeff a' m*coeff b' n=(d:Int)*(e:Int) := by
      have h1:=hsa m; have h2:=hsb n
      rw [h1,h2] at htop
      simpa [Int.neg_mul_neg] using htop
    have hh : ∀ i, conv a' b' i=((coeff a' m).natAbs:Int)*((coeff b' n).natAbs:Int)*coeff f i := by
      intro i
      have h1:=conv_scale_left b hsa i
      have h2:=conv_scale_right a' hsb i
      rw [h2] at h1
      simp at h1
      rw [←hda,←heb,htop',←h1,h]
    exact descent f m n hm hn _ _ (Int.natAbs_pos.mpr ha'.1) (Int.natAbs_pos.mpr hb'.1) a' b' ha' hb' hda heb hh

theorem prime_not_dvd_one {p : Nat} (hp : Prime p) : ¬(p:Int)∣(1:Int) := by
  intro h
  have h' : p∣1 := Int.natCast_dvd_natCast.mp h
  have := Nat.le_of_dvd (by decide : 0<1) h'
  have := hp.1
  omega

theorem integral_eisen {f : List Int} {N : Nat} (hf : Degree f N) (hf1 : coeff f N=1)
    {p : Nat} (hp : Prime p) (hlow : ∀ i,i<N→(p:Int)∣coeff f i)
    (hc : ¬((p*p:Nat):Int)∣coeff f 0) : ¬IntegralFactor f := by
  intro h
  obtain ⟨a,b,m,n,hm,hn,ha,hb,hma,hnb,he⟩:=h
  obtain ⟨hz,ht⟩:=degree_coeff_ge ha hb
  have hdf : Degree f (m+n) := by
    refine ⟨?_,?_⟩
    · rw [←he,ht,hma,hnb]; decide
    · intro i hi; rw [←he,hz i hi]
  have hmn := degree_unique hdf hf
  obtain ⟨i,hi,hia,hila⟩ := least_nondiv a m ⟨m,by omega,by rw [hma]; exact prime_not_dvd_one hp⟩
  obtain ⟨j,hj,hjb,hjlb⟩ := least_nondiv b n ⟨n,by omega,by rw [hnb]; exact prime_not_dvd_one hp⟩
  have hsum : i+j=N := by
    apply Classical.byContradiction
    intro hneq
    have hlt:i+j<N:=by omega
    have h := first_conv a b i j hila hjlb
    rw [he] at h
    have h' := Int.dvd_sub (hlow _ hlt) h
    have heq : coeff f (i+j)-(coeff f (i+j)-coeff a i*coeff b j)=coeff a i*coeff b j := by omega
    rw [heq] at h'
    exact (prime_dvd_mul hp h').elim hia hjb
  have hpA : (p:Int)∣coeff a 0 := hila 0 (by omega)
  have hpB : (p:Int)∣coeff b 0 := hjlb 0 (by omega)
  obtain ⟨x,hx⟩ := hpA
  obtain ⟨y,hy⟩ := hpB
  apply hc
  refine ⟨x*y,?_⟩
  calc
    coeff f 0=conv a b 0 := (he 0).symm
    _=coeff a 0*coeff b 0 := by cases a <;> simp [conv,coeff]
    _=((p*p:Nat):Int)*(x*y) := by rw [hx,hy]; change ((p:Int)*x)*((p:Int)*y)=(p:Int)*(p:Int)*(x*y); ac_rfl

theorem eisen {f : List Int} {N : Nat} (hf : Degree f N) (hf1 : coeff f N=1)
    {p : Nat} (hp : Prime p) (hlow : ∀ i,i<N→(p:Int)∣coeff f i)
    (hc : ¬((p*p:Nat):Int)∣coeff f 0) : IrreducibleQ f :=
  fun h => integral_eisen hf hf1 hp hlow hc (gauss hf hf1 h)

end LoomE3.Poly12.MathGauss

namespace LoomE3.Poly12.MathGauss
open LoomE3.Poly12.IntList

def addS : List Int → List Int → List Int
  | [],b => b
  | a,[] => a
  | a::as,b::bs => (a+b)::addS as bs

def scaleS (x : Int) (a : List Int) : List Int := a.map (fun y=> x*y)

def mulS : List Int → List Int → List Int
  | [],_ => []
  | x::xs,b => addS (scaleS x b) (0::mulS xs b)

def EqP (a b : List Int) : Prop := ∀ i, coeff a i=coeff b i

theorem EqP.refl (a : List Int) : EqP a a := fun _=>rfl
theorem EqP.symm {a b : List Int} (h : EqP a b) : EqP b a := fun i=>(h i).symm
theorem EqP.trans {a b c : List Int} (h : EqP a b) (k : EqP b c) : EqP a c := fun i=>(h i).trans (k i)

theorem ca (a b : List Int) (i : Nat) : coeff (addS a b) i=coeff a i+coeff b i := by
  induction a generalizing b i with
  | nil => simp [addS,coeff]
  | cons x xs ih => cases b <;> cases i <;> simp [addS,coeff,ih]

theorem cs (x : Int) (a : List Int) (i : Nat) : coeff (scaleS x a) i=x*coeff a i := by
  exact coeff_map _ (by simp) a i

theorem cm (a b : List Int) (i : Nat) : coeff (mulS a b) i=conv a b i := by
  induction a generalizing i with
  | nil => rfl
  | cons x xs ih => cases i <;> simp [mulS,ca,cs,coeff,conv,ih]

theorem addCong {a b c d : List Int} (h : EqP a b) (k : EqP c d) :
    EqP (addS a c) (addS b d) := by
  intro i; simp [ca,h i,k i]

theorem mulCong {a b c d : List Int} (h : EqP a b) (k : EqP c d) :
    EqP (mulS a c) (mulS b d) := by
  intro i
  have h' : ∀ i, coeff a i=1*coeff b i := by intro i; simpa using h i
  have k' : ∀ i, coeff c i=1*coeff d i := by intro i; simpa using k i
  have hl := conv_scale_left c h' i
  have hr := conv_scale_right b k' i
  simp at hl hr
  simpa [cm,hl,hr]

theorem conv_nil_right (a : List Int) (i : Nat) : conv a [] i=0 := by
  induction a generalizing i with
  | nil=>rfl
  | cons x xs ih => cases i <;> simp [conv,coeff,ih]

theorem conv_cons_right (a : List Int) (b : Int) (bs : List Int) (i : Nat) :
    conv a (b::bs) (i+1)=b*coeff a (i+1)+conv a bs i := by
  induction a generalizing i with
  | nil => simp [conv,coeff]
  | cons a as ih =>
    cases i with
    | zero => simp [conv,coeff,Int.mul_comm,Int.add_comm]; cases as <;> simp [conv,coeff,Int.mul_comm]
    | succ i =>
      simp [conv,coeff,ih]
      ac_rfl

theorem conv_comm (a b : List Int) (i : Nat) : conv a b i=conv b a i := by
  induction a generalizing i with
  | nil => simp [conv,conv_nil_right]
  | cons x xs ih =>
    cases i with
    | zero => cases b <;> simp [conv,coeff,Int.mul_comm]
    | succ i => rw [conv,conv_cons_right,ih]

theorem conv_add_right (a b c : List Int) (i : Nat) :
    conv a (addS b c) i=conv a b i+conv a c i := by
  induction a generalizing i with
  | nil=>simp [conv]
  | cons x xs ih =>
    cases i with
    | zero=>simp [conv,ca,Int.mul_add]
    | succ i=>simp [conv,ca,Int.mul_add,ih]; ac_rfl

theorem conv_add_left (a b c : List Int) (i : Nat) :
    conv (addS a b) c i=conv a c i+conv b c i := by
  rw [conv_comm (addS a b),conv_add_right,conv_comm c a,conv_comm c b]

theorem mulAddL (a b c : List Int) : EqP (mulS (addS a b) c) (addS (mulS a c) (mulS b c)) := by
  intro i; simp [cm,ca,conv_add_left]

theorem mulAddR (a b c : List Int) : EqP (mulS a (addS b c)) (addS (mulS a b) (mulS a c)) := by
  intro i; simp [cm,ca,conv_add_right]

theorem mulScaleR (x : Int) (a b : List Int) : EqP (mulS a (scaleS x b)) (scaleS x (mulS a b)) := by
  intro i; simp [cm,cs,conv_scale_right a (cs x b)]

theorem mulAssoc (a b c : List Int) : EqP (mulS (mulS a b) c) (mulS a (mulS b c)) := by
  induction a with
  | nil => intro i; rfl
  | cons x xs ih =>
    intro i
    rw [cm,cm,mulS,conv_add_left,conv_scale_left c (cs x b)]
    cases i with
    | zero => simp [conv,cm]
    | succ i =>
      simp only [conv,Int.zero_mul,Int.zero_add,cm]
      have hh := ih i
      simp only [cm] at hh
      rw [hh]

/-- Formal substitution by X+s, never using values at points. -/
def translate (s : Int) : List Int → List Int
  | [] => []
  | a::as => addS [a] (mulS [s,1] (translate s as))

theorem trCons (s x : Int) (a : List Int) : translate s (x::a)=addS [x] (mulS [s,1] (translate s a)) := rfl

theorem translate_cong (s : Int) {a b : List Int} (h : EqP a b) : EqP (translate s a) (translate s b) := by
  induction a generalizing b with
  | nil =>
    induction b with
    | nil => exact EqP.refl _
    | cons x xs ih =>
      have hx : x=0 := (h 0).symm
      have ht : EqP [] xs := fun i=>h (i+1)
      intro i
      rw [trCons,ca,hx]
      have ht' := mulCong (EqP.refl [s,1]) (ih ht).symm i
      simp [coeff,translate] at ht' ⊢
      simp [ht',cm,conv_nil_right]
      cases i <;> simp [coeff]
  | cons x xs ih =>
    cases b with
    | nil =>
      have hx : x=0 := h 0
      have ht : EqP xs [] := fun i=>h (i+1)
      intro i; rw [trCons,ca,hx]
      have ht' := mulCong (EqP.refl [s,1]) (ih ht) i
      simp [coeff,translate] at ht' ⊢
      simp [ht',cm,conv_nil_right]
      cases i <;> simp [coeff]
    | cons y ys =>
      have hx:x=y:=h 0
      have ht : EqP xs ys := fun i=>h (i+1)
      rw [trCons,trCons,hx]
      exact addCong (EqP.refl _) (mulCong (EqP.refl _) (ih ht))

theorem translate_add (s : Int) (a b : List Int) :
    EqP (translate s (addS a b)) (addS (translate s a) (translate s b)) := by
  induction a generalizing b with
  | nil => simp [addS,translate,EqP.refl]
  | cons x xs ih =>
    cases b with
    | nil =>
      intro i; simp [addS,translate,ca,coeff]
    | cons y ys =>
      intro i
      rw [addS,trCons,trCons,trCons]
      have ht := mulCong (EqP.refl [s,1]) (ih ys) i
      simp only [ca] at ⊢
      rw [ht,mulAddR _ _ _ i,ca]
      cases i <;> simp [coeff] <;> ac_rfl

theorem translate_scale (s x : Int) (a : List Int) :
    EqP (translate s (scaleS x a)) (scaleS x (translate s a)) := by
  induction a with
  | nil => intro i; rfl
  | cons y ys ih =>
    intro i
    change coeff (translate s (x*y::scaleS x ys)) i=coeff (scaleS x (translate s (y::ys))) i
    rw [trCons,trCons,ca,cs,ca,Int.mul_add]
    rw [mulCong (EqP.refl [s,1]) ih i,mulScaleR _ _ _ i,cs]
    cases i <;> simp [coeff]

theorem translate_zero_cons (s : Int) (a : List Int) :
    EqP (translate s (0::a)) (mulS [s,1] (translate s a)) := by
  intro i; rw [trCons,ca]; cases i <;> simp [coeff]

theorem conv_single (x : Int) (a : List Int) (i : Nat) : conv [x] a i=x*coeff a i := by
  cases i <;> simp [conv]

theorem translate_mul (s : Int) (a b : List Int) :
    EqP (translate s (mulS a b)) (mulS (translate s a) (translate s b)) := by
  induction a with
  | nil=>intro i; rfl
  | cons x xs ih =>
    intro i
    rw [mulS,translate_add s _ _ i,ca]
    rw [translate_scale s x b i,translate_zero_cons s _ i,cs]
    rw [mulCong (EqP.refl [s,1]) ih i]
    rw [←mulAssoc [s,1] (translate s xs) (translate s b) i,trCons,mulAddL _ _ _ i,ca]
    -- multiplication by a scalar polynomial equals scaling.
    simp [cm,conv_single]

theorem tr_degree (s : Int) (a : List Int) (m : Nat) (ha : Degree a m) :
    Degree (translate s a) m ∧ coeff (translate s a) m=coeff a m := by
  induction a generalizing m with
  | nil=>exact False.elim (ha.1 rfl)
  | cons x xs ih =>
    cases m with
    | zero =>
      have hs : EqP xs [] := fun i=>ha.2 (i+1) (by omega)
      have ht : EqP (translate s (x::xs)) [x] := by
        intro i
        rw [trCons,ca,mulCong (EqP.refl _) (translate_cong s hs) i,cm]
        simp [translate,conv_nil_right]
      refine ⟨⟨?_,?_⟩,?_⟩
      · rw [ht 0]; exact ha.1
      · intro i hi; rw [ht i]; cases i <;> simp [coeff] at *
      · exact ht 0
    | succ m =>
      have ht : Degree xs m := ⟨ha.1,fun i hi=>ha.2 (i+1) (by omega)⟩
      obtain ⟨hd,hl⟩:=ih m ht
      have hlin : Degree [s,1] 1 := by
        refine ⟨by simp [coeff],?_⟩
        intro i hi
        cases i with
        | zero=>omega
        | succ i=>cases i <;> simp [coeff] at *
      obtain ⟨hh,he⟩:=degree_coeff_ge hlin hd
      have htop : coeff (translate s (x::xs)) (m+1)=coeff (x::xs) (m+1) := by
        rw [trCons,ca,cm,show m+1=1+m by omega,he]
        rw [Nat.add_comm 1 m]
        simp [coeff,hl]
      refine ⟨⟨by rw [htop];exact ha.1,?_⟩,htop⟩
      intro i hi
      rw [trCons,ca,cm,hh i (by omega)]
      cases i <;> simp [coeff] at *

theorem translate_scale_factor (s : Int) {f a b : List Int} {d e : Nat}
    (h : ∀ i, conv a b i=(d:Int)*(e:Int)*coeff f i) :
    ∀ i, conv (translate s a) (translate s b) i=(d:Int)*(e:Int)*coeff (translate s f) i := by
  have h' : EqP (mulS a b) (scaleS ((d:Int)*(e:Int)) f) := by
    intro i; simp [cm,cs,h]
  intro i
  rw [←cm,←translate_mul s a b i,translate_cong s h' i,translate_scale s _ _ i,cs]

theorem rational_translate (s : Int) (f : List Int) (h : RationalFactor f) :
    RationalFactor (translate s f) := by
  obtain ⟨a,b,m,n,d,e,hm,hn,hd,he,ha,hb,hf⟩ := h
  exact ⟨translate s a,translate s b,m,n,d,e,hm,hn,hd,he,(tr_degree s a m ha).1,(tr_degree s b n hb).1,translate_scale_factor s hf⟩

theorem coeffZ_eq (a : List Int) (i : Nat) : coeffZ a i=coeff a i := by
  induction a generalizing i with
  | nil => rfl
  | cons x xs ih => cases i <;> simp [coeffZ,coeff,ih]

theorem convZ_eq (a b : List Int) (i : Nat) : convZ a b i=conv a b i := by
  induction a generalizing i with
  | nil=>rfl
  | cons x xs ih=>cases i <;> simp [conv,convZ,coeffZ_eq,ih]

theorem addP_eq (a b : List Int) : EqP (addP a b) (addS a b) := by
  intro i
  rw [←coeffZ_eq,coeff_addP,coeffZ_eq,coeffZ_eq,ca]

theorem mulP_eq (a b : List Int) : EqP (mulP a b) (mulS a b) := by
  intro i
  rw [←coeffZ_eq,coeff_mulP,convZ_eq,cm]

theorem consP_eq (a : Int) (as : List Int) : EqP (consP a as) (a::as) := by
  intro i
  rw [←coeffZ_eq,coeff_consP,coeffZ_eq]

theorem shiftP_eq (a : List Int) : EqP (shiftP a) (translate 1 a) := by
  induction a with
  | nil=>exact EqP.refl _
  | cons x xs ih =>
    rw [shiftP,trCons]
    exact (addP_eq _ _).trans (addCong (consP_eq _ _) ((mulP_eq _ _).trans (mulCong (EqP.refl _) ih)))

theorem coeff_length_zero (a : List Int) (i : Nat) (hi : a.length≤i) : coeff a i=0 := by
  induction a generalizing i with
  | nil=>rfl
  | cons x xs ih =>
    cases i with
    | zero=>simp at hi
    | succ i=>exact ih i (by simp at hi; omega)

theorem coeff_last (a : List Int) (h : a ≠ []) :
    coeff a (a.length-1)=a.getLastD 0 := by
  induction a with
  | nil=>contradiction
  | cons x xs ih =>
    cases xs with
    | nil=>rfl
    | cons y ys =>
      have hrec:=ih (by simp)
      simp only [List.length_cons,Nat.add_sub_cancel]
      change coeff (x::y::ys) (ys.length+1)=(x::y::ys).getLastD 0
      change coeff (y::ys) ys.length=(y::ys).getLastD x
      simpa only [List.length_cons,Nat.add_sub_cancel,List.getLastD_cons] using hrec

theorem monic_degree (a : List Int) (h : a.getLastD 0=1) :
    Degree a (a.length-1) ∧ coeff a (a.length-1)=1 := by
  have hne : a≠[] := by intro he; simp [he] at h
  have hn : 0<a.length := by cases a <;> simp_all
  have hl := coeff_last a hne
  rw [h] at hl
  refine ⟨⟨by rw [hl]; decide,?_⟩,hl⟩
  intro i hi
  exact coeff_length_zero a i (by omega)

theorem allowed_prime (p : Nat) (h : p=2∨p=3∨p=5∨p=7) : Prime p := by
  refine ⟨by omega,?_⟩
  intro d hd
  have hdle : d≤p := Nat.le_of_dvd (by omega) hd
  have hcases : d=0∨d=1∨d=2∨d=3∨d=4∨d=5∨d=6∨d=7 := by omega
  rcases h with rfl|rfl|rfl|rfl <;> rcases hcases with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> simp_all

theorem eisen_shift_irreducible (as : List Int) (p s : Nat)
    (hmono : as.getLastD 0=1) (_hdeg : 2≤as.length)
    (hp : p=2∨p=3∨p=5∨p=7) (hs : s=0∨s=1)
    (hlower : ∀ i, i+1<as.length → (Int.ofNat p) ∣ coeffZ (if s=0 then as else shiftP as) i)
    (hconst : ¬ (Int.ofNat (p*p)) ∣ coeffZ (if s=0 then as else shiftP as) 0) :
    IrreducibleQ as := by
  obtain ⟨hm,hmc⟩:=monic_degree as hmono
  have hp' := allowed_prime p hp
  rcases hs with rfl|rfl
  · apply eisen hm hmc hp'
    · intro i hi
      simpa [coeffZ_eq] using hlower i (by omega)
    · simpa [coeffZ_eq] using hconst
  · obtain ⟨hd,ht⟩:=tr_degree 1 as (as.length-1) hm
    have hir : IrreducibleQ (translate 1 as) := by
      apply eisen hd (ht.trans hmc) hp'
      · intro i hi
        have h := hlower i (by omega)
        simp only [show ¬ (1:Nat)=0 by decide,ite_false,coeffZ_eq] at h
        rwa [shiftP_eq as i] at h
      · simp only [show ¬ (1:Nat)=0 by decide,ite_false,coeffZ_eq] at hconst
        rwa [shiftP_eq as 0] at hconst
    intro h
    exact hir (rational_translate 1 as h)

end LoomE3.Poly12.MathGauss

namespace LoomE3.Poly12.MathGauss
open LoomE3.Poly12.IntList

/-- Truncation only removes positions known by actual degree to be zero. -/
theorem coeff_take_lt (a : List Int) (k i : Nat) (hi : i<k) :
    coeff (a.take k) i=coeff a i := by
  induction a generalizing k i with
  | nil=>simp [coeff]
  | cons x xs ih=>
    cases k with
    | zero=>omega
    | succ k=>
      cases i with
      | zero=>rfl
      | succ i=>exact ih k i (by omega)

theorem degree_len {a : List Int} {m : Nat} (h : Degree a m) : m<a.length := by
  by_cases hl:m<a.length
  · exact hl
  · exact False.elim (h.1 (coeff_length_zero a m (by omega)))

def trim (a : List Int) (m : Nat) : List Int := a.take (m+1)

theorem trim_length {a : List Int} {m : Nat} (h : Degree a m) :
    (trim a m).length=m+1 := by
  have hl:=degree_len h
  simp [trim,List.length_take,Nat.min_eq_left (show m+1≤a.length by omega)]

theorem trim_eq {a : List Int} {m : Nat} (h : Degree a m) :
    EqP (trim a m) a := by
  intro i
  by_cases hi:i<m+1
  · exact coeff_take_lt a (m+1) i hi
  · rw [coeff_length_zero _ _ (by rw [trim_length h]; omega),h.2 i (by omega)]

theorem trim_last {a : List Int} {m : Nat} (h : Degree a m) (hl : coeff a m=1) :
    (trim a m).getLastD 0=1 := by
  have hlen:=trim_length h
  have hne : trim a m≠[] := by intro he; simp [he] at hlen
  have ht:=coeff_last (trim a m) hne
  rw [hlen,Nat.add_sub_cancel] at ht
  rw [←ht,trim_eq h m,hl]

theorem degree_eq {a b : List Int} {m : Nat} (h : EqP a b) (hb : Degree b m) : Degree a m := by
  refine ⟨?_,?_⟩
  · rw [h m];exact hb.1
  · intro i hi;rw [h i];exact hb.2 i hi

/-- Bound the stored length of each existing integer-list operation. Together
with the exact leading coefficient this rules out unaccounted trailing padding. -/
theorem consP_len_le (a : Int) (as : List Int) :
    (consP a as).length≤as.length+1 := by
  unfold consP
  split <;> simp

theorem scaleP_len_le (a : Int) (bs : List Int) : (scaleP a bs).length≤bs.length := by
  induction bs with
  | nil=>simp [scaleP]
  | cons b bs ih=>
    rw [scaleP]
    split
    · simp
    · simp [List.length_cons,ih]

theorem addP_len_le (a b : List Int) :
    (addP a b).length≤max a.length b.length := by
  induction a generalizing b with
  | nil=>simp [addP]
  | cons x xs ih=>
    cases b with
    | nil=>simp [addP]
    | cons y ys=>
      rw [addP]
      have h:=consP_len_le (x+y) (addP xs ys)
      have ht:=ih ys
      simp only [List.length_cons]
      omega

theorem mulP_len_le (a b : List Int) :
    (mulP a b).length≤a.length+b.length-1 := by
  induction a generalizing b with
  | nil=>simp [mulP]
  | cons x xs ih=>
    cases b with
    | nil=>simp [mulP]
    | cons y ys=>
      have hs:=scaleP_len_le x (y::ys)
      have ht:=ih (y::ys)
      have hc:=consP_len_le 0 (mulP xs (y::ys))
      have ha:=addP_len_le (scaleP x (y::ys)) (consP 0 (mulP xs (y::ys)))
      rw [mulP]
      simp only [List.length_cons] at *
      omega

/-- Coefficient equality plus equal length is exact list equality. -/
theorem eq_list_of_coeff {a b : List Int} (hl : a.length=b.length) (h : EqP a b) : a=b := by
  induction a generalizing b with
  | nil=>cases b <;> simp_all
  | cons x xs ih=>
    cases b with
    | nil=>simp at hl
    | cons y ys=>
      have hh:x=y:=h 0
      have ht : EqP xs ys := fun i=>h (i+1)
      have hlen:xs.length=ys.length:=by simp at hl;exact hl
      rw [hh,ih hlen ht]

/-- If a monic list f is the formal product of monic lists of length exactly
m+1 and n+1, its implemented mulP result is that same canonical list, not merely
a polynomial congruent to it. -/
theorem monic_product_list {f a b : List Int} {m n : Nat}
    (hf : f.getLastD 0=1)
    (ha : Degree a m) (hb : Degree b n)
    (hla : a.length=m+1) (hlb : b.length=n+1)
    (hprod : ∀ i,conv a b i=coeff f i) :
    f=mulP a b ∧ f.length=m+n+1 := by
  have hp : EqP (mulP a b) f := fun i=>by rw [←coeffZ_eq,coeff_mulP,convZ_eq,hprod]
  obtain ⟨hz,ht⟩:=degree_coeff_ge ha hb
  have hfdeg : Degree f (m+n) := by
    refine ⟨?_,?_⟩
    · rw [←hprod,ht]
      exact fun h0=>(Int.mul_eq_zero.mp h0).elim ha.1 hb.1
    · intro i hi;rw [←hprod,hz i hi]
  have hn : m+n=f.length-1:=degree_unique hfdeg (monic_degree f hf).1
  have hflen : 0<f.length := by have hh:=degree_len hfdeg; omega
  have hflen' : f.length=m+n+1 := by omega
  have hmuldeg := degree_eq hp hfdeg
  have hmullo := degree_len hmuldeg
  have hmulhi := mulP_len_le a b
  rw [hla,hlb] at hmulhi
  have hmul : (mulP a b).length=f.length := by omega
  exact ⟨(eq_list_of_coeff hmul hp).symm,hflen'⟩

theorem trimmed_product {f a b : List Int} {m n : Nat}
    (hf : f.getLastD 0=1) (ha : Degree a m) (hb : Degree b n)
    (hprod : ∀ i,conv a b i=coeff f i) :
    f=mulP (trim a m) (trim b n) ∧ f.length=m+n+1 := by
  have hta := trim_eq ha
  have htb := trim_eq hb
  have hca : ∀ i, coeff (trim a m) i=1*coeff a i := fun i=>by simp [hta i]
  have hcb : ∀ i, coeff (trim b n) i=1*coeff b i := fun i=>by simp [htb i]
  have he : ∀ i, conv (trim a m) (trim b n) i=coeff f i := by
    intro i
    rw [conv_scale_left (trim b n) hca i,conv_scale_right a hcb i,Int.one_mul,Int.one_mul,hprod]
  exact monic_product_list hf (degree_eq hta ha) (degree_eq htb hb) (trim_length ha) (trim_length hb) he

/-- The exact rational-transfer contract used by the source answer.2 theorem.
    Arbitrary rational factorization first becomes monic integral factors by
    Gauss; canonical trimming and a formal coefficient equality justify exact
    list multiplication, then choose the smaller factor. -/
theorem rational_transfer_core (f : List Int) (hf : f.getLastD 0=1) (_hlen : 2≤f.length)
    (hr : RationalFactor f) :
    ∃ g h : List Int, g.getLastD 0=1 ∧ 2≤g.length ∧ h.getLastD 0=1 ∧ 2≤h.length ∧
      f=mulP g h ∧ 2*(g.length-1)≤f.length-1 := by
  obtain ⟨a,b,m,n,hm,hn,ha,hb,hma,hnb,hprod⟩ := gauss (monic_degree f hf).1 (monic_degree f hf).2 hr
  have hal:=trim_last ha hma
  have hbl:=trim_last hb hnb
  have hla:=trim_length ha
  have hlb:=trim_length hb
  by_cases hmn:m≤n
  · obtain ⟨hfg,hflen⟩:=trimmed_product hf ha hb hprod
    refine ⟨trim a m,trim b n,hal,by omega,hbl,by omega,hfg,?_⟩
    rw [hla,hflen]
    omega
  · have hprod' : ∀ i, conv b a i=coeff f i := fun i=>by rw [conv_comm,hprod]
    obtain ⟨hfg,hflen⟩:=trimmed_product hf hb ha hprod'
    refine ⟨trim b n,trim a m,hbl,by omega,hal,by omega,hfg,?_⟩
    rw [hlb,hflen]
    omega

end LoomE3.Poly12.MathGauss
