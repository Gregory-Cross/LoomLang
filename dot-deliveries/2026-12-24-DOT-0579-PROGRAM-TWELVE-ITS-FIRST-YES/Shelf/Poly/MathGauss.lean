import Init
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

#print axioms prime_factor
#print axioms no_zero_mod
#print axioms descent
#print axioms gauss
#print axioms integral_eisen
#print axioms eisen
end LoomE3.Poly12.MathGauss
