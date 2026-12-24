import SignedMath
namespace Fraction647
open Signed641
abbrev Fraction := S × Nat
def Canonical (f:Fraction):Prop := Good f.1 ∧ 0<f.2 ∧ Nat.gcd (abs f.1) f.2 = 1
def Cross (a b:Fraction):Prop := value a.1 * (b.2:Int) = value b.1 * (a.2:Int)
def normalize (n:S)(d:Nat):Fraction :=
  let g:=Nat.gcd (abs n) d
  ((dividePositive n g).1,d/g)

theorem abs_negative (n:Nat):abs (negative n)=n := by
  unfold negative
  split <;> simp_all [abs]

theorem exact_div_abs_rem (n:S)(g:Nat)(h:abs n % g = 0):
    abs (dividePositive n g).1 = abs n / g ∧ (dividePositive n g).2=0 := by
  cases n with
  | pos x => simp_all [dividePositive,abs,fromNat]
  | neg x =>
    change x%g=0 at h
    simp only [dividePositive,h,ite_true]
    change abs (negative (x/g)) = x/g ∧ True
    exact ⟨abs_negative _,True.intro⟩

theorem reduced_gcd (a d:Nat)(hd:0<d):
    Nat.gcd (a / Nat.gcd a d) (d / Nat.gcd a d)=1 := by
  let g:=Nat.gcd a d
  have hg:0<g:=Nat.gcd_pos_of_pos_right a hd
  have ha:a/g*g=a:=Nat.div_mul_cancel (Nat.gcd_dvd_left a d)
  have hd':d/g*g=d:=Nat.div_mul_cancel (Nat.gcd_dvd_right a d)
  have he:Nat.gcd (a/g) (d/g)*g=g:=by
    rw [←Nat.gcd_mul_right,ha,hd']
  exact Nat.mul_right_cancel hg (by simpa using he)

theorem normalize_canonical (n:S)(d:Nat)(hd:0<d):Canonical (normalize n d) := by
  let g:=Nat.gcd (abs n) d
  have hg:0<g:=Nat.gcd_pos_of_pos_right (abs n) hd
  have hgd:g∣d:=Nat.gcd_dvd_right (abs n) d
  have hm:abs n % g=0:=Nat.mod_eq_zero_of_dvd (Nat.gcd_dvd_left (abs n) d)
  have ha:abs (dividePositive n g).1=abs n/g:=(exact_div_abs_rem n g hm).1
  change Good (dividePositive n g).1 ∧ 0<d/g ∧ Nat.gcd (abs (dividePositive n g).1) (d/g)=1
  refine ⟨divide_good n g,Nat.div_pos (Nat.le_of_dvd hd hgd) hg,?_⟩
  rw [ha]
  exact reduced_gcd (abs n) d hd

theorem normalize_cross (n:S)(d:Nat)(hd:0<d):Cross (normalize n d) (n,d) := by
  let g:=Nat.gcd (abs n) d
  have hg:0<g:=Nat.gcd_pos_of_pos_right (abs n) hd
  have hm:abs n % g=0:=Nat.mod_eq_zero_of_dvd (Nat.gcd_dvd_left (abs n) d)
  have hr:(dividePositive n g).2=0:=(exact_div_abs_rem n g hm).2
  have he: value (dividePositive n g).1 * (g:Int) = value n := by
    have h:=(divide_identity n g hg).1
    rw [hr,Int.ofNat_zero,Int.add_zero] at h
    exact h
  have hdn:d/g*g=d:=Nat.div_mul_cancel (Nat.gcd_dvd_right (abs n) d)
  have hdi:((d/g:Nat):Int)*(g:Int)=(d:Int):=by
    exact_mod_cast hdn
  change value (dividePositive n g).1 * (d:Int) = value n * ((d/g:Nat):Int)
  calc
    _ = value (dividePositive n g).1 * (((d/g:Nat):Int)*(g:Int)) := by rw [hdi]
    _ = (value (dividePositive n g).1 * (g:Int))*((d/g:Nat):Int) := by ac_rfl
    _ = _ := by rw [he]

theorem canonical_unique (a b:Fraction)(ha:Canonical a)(hb:Canonical b)(h:Cross a b):a=b := by
  rcases a with ⟨x,d⟩
  rcases b with ⟨y,e⟩
  rcases ha with ⟨hx,hd,hc⟩
  rcases hb with ⟨hy,he,hc'⟩
  change value x*(e:Int)=value y*(d:Int) at h
  have hnat:abs x * e=abs y * d := by
    have hh:=congrArg Int.natAbs h
    simpa [Int.natAbs_mul,←abs_value] using hh
  have hcd:Nat.Coprime d (abs x):=by
    change Nat.gcd d (abs x)=1
    rw [Nat.gcd_comm]
    exact hc
  have hce:Nat.Coprime e (abs y):=by
    change Nat.gcd e (abs y)=1
    rw [Nat.gcd_comm]
    exact hc'
  have h1:d∣e := hcd.dvd_of_dvd_mul_left (by rw [hnat];exact ⟨abs y,Nat.mul_comm _ _⟩)
  have h2:e∣d := hce.dvd_of_dvd_mul_left (by rw [←hnat];exact ⟨abs x,Nat.mul_comm _ _⟩)
  have hde:d=e:=Nat.dvd_antisymm h1 h2
  subst e
  have hd0:(d:Int)≠0:=by omega
  have hv:=congrArg (fun z:Int=>z/(d:Int)) h
  rw [Int.mul_ediv_cancel _ hd0,Int.mul_ediv_cancel _ hd0] at hv
  have hxy:=Signed641.canonical_unique x y hx hy hv
  subst y
  rfl

def signFor (n d:S):S := match d with | .pos _=>n | .neg _=>negate n
def ofTwo (n d:S):Option Fraction := if abs d=0 then none else some (normalize (signFor n d) (abs d))

theorem ofTwo_zero (n d:S)(h:abs d=0):ofTwo n d=none:=by simp [ofTwo,h]

theorem ofTwo_nonzero (n d:S)(h:0<abs d):
    ∃ f,ofTwo n d=some f ∧ Canonical f ∧ value f.1 * value d = value n * (f.2:Int) := by
  let f:=normalize (signFor n d) (abs d)
  refine ⟨f,by simp [ofTwo,f,show abs d≠0 by omega],normalize_canonical _ _ h,?_⟩
  have hc:=normalize_cross (signFor n d) (abs d) h
  change value f.1 * (abs d:Int) = value (signFor n d) * (f.2:Int) at hc
  cases d with
  | pos k=>simpa [signFor,abs,value] using hc
  | neg k=>
    simp only [signFor,abs,negate_value] at hc
    change value f.1 * -(k:Int)=value n*(f.2:Int)
    rw [Int.mul_neg,Int.neg_mul] at *
    omega

def plus (a b:Fraction):Fraction :=
  normalize (add (multiply a.1 (fromNat b.2)) (multiply b.1 (fromNat a.2))) (a.2*b.2)
def minus (a b:Fraction):Fraction :=
  normalize (subtract (multiply a.1 (fromNat b.2)) (multiply b.1 (fromNat a.2))) (a.2*b.2)
def times (a b:Fraction):Fraction :=
  normalize (multiply a.1 b.1) (a.2*b.2)
def over (a b:Fraction):Option Fraction :=
  if abs b.1=0 then none else
  some (normalize (signFor (multiply a.1 (fromNat b.2)) b.1) (a.2*abs b.1))

theorem plus_spec (a b:Fraction)(ha:Canonical a)(hb:Canonical b):
    Canonical (plus a b) ∧
    value (plus a b).1 * ((a.2*b.2:Nat):Int) =
      (value a.1*(b.2:Int)+value b.1*(a.2:Int))*((plus a b).2:Int) := by
  have h:0<a.2*b.2:=Nat.mul_pos ha.2.1 hb.2.1
  constructor
  · exact normalize_canonical _ _ h
  · exact (by
      simpa only [plus,Cross,add_value,multiply_value,fromNat_value] using
        normalize_cross (add (multiply a.1 (fromNat b.2)) (multiply b.1 (fromNat a.2))) (a.2*b.2) h)

theorem minus_spec (a b:Fraction)(ha:Canonical a)(hb:Canonical b):
    Canonical (minus a b) ∧
    value (minus a b).1 * ((a.2*b.2:Nat):Int) =
      (value a.1*(b.2:Int)-value b.1*(a.2:Int))*((minus a b).2:Int) := by
  have h:0<a.2*b.2:=Nat.mul_pos ha.2.1 hb.2.1
  constructor
  · exact normalize_canonical _ _ h
  · exact (by
      simpa only [minus,Cross,subtract_value,multiply_value,fromNat_value] using
        normalize_cross (subtract (multiply a.1 (fromNat b.2)) (multiply b.1 (fromNat a.2))) (a.2*b.2) h)

theorem times_spec (a b:Fraction)(ha:Canonical a)(hb:Canonical b):
    Canonical (times a b) ∧
    value (times a b).1 * ((a.2*b.2:Nat):Int) =
      (value a.1*value b.1)*((times a b).2:Int) := by
  have h:0<a.2*b.2:=Nat.mul_pos ha.2.1 hb.2.1
  constructor
  · exact normalize_canonical _ _ h
  · exact (by
      simpa only [times,Cross,multiply_value] using
        normalize_cross (multiply a.1 b.1) (a.2*b.2) h)

theorem over_zero (a b:Fraction)(h:abs b.1=0):over a b=none:=by simp [over,h]

theorem over_spec (a b:Fraction)(ha:Canonical a)(hb:Canonical b)(hn:0<abs b.1):
    ∃ f,over a b=some f ∧ Canonical f ∧
        value f.1 * ((a.2:Int)*value b.1) =
          (value a.1*(b.2:Int))*(f.2:Int) := by
  let f:=normalize (signFor (multiply a.1 (fromNat b.2)) b.1) (a.2*abs b.1)
  have hp:0<a.2*abs b.1:=Nat.mul_pos ha.2.1 hn
  refine ⟨f,by simp [over,f,show abs b.1≠0 by omega],normalize_canonical _ _ hp,?_⟩
  have hc:=normalize_cross (signFor (multiply a.1 (fromNat b.2)) b.1) (a.2*abs b.1) hp
  change value f.1 * ((a.2*abs b.1:Nat):Int) =
     value (signFor (multiply a.1 (fromNat b.2)) b.1) * (f.2:Int) at hc
  rcases b with ⟨y,e⟩
  cases y with
  | pos k=>
    change value f.1 * ((a.2:Int)*(k:Int)) = (value a.1*(e:Int))*(f.2:Int)
    simpa only [Prod.fst,Prod.snd,abs,signFor,multiply_value,fromNat_value,Int.natCast_mul] using hc
  | neg k=>
    simp only [abs,signFor,negate_value,multiply_value,fromNat_value,Int.natCast_mul,Int.neg_mul] at hc
    change value f.1 * ((a.2:Int)* -(k:Int)) = (value a.1*(e:Int))*(f.2:Int)
    rw [Int.mul_neg,Int.mul_neg]
    omega

def compareFrac (a b:Fraction):Nat :=
  Signed641.compare (multiply a.1 (fromNat b.2)) (multiply b.1 (fromNat a.2))

theorem compare_spec (a b:Fraction):
    compareFrac a b = orderInt (value a.1*(b.2:Int)) (value b.1*(a.2:Int)) := by
  unfold compareFrac
  rw [compare_value _ _ (multiply_good _ _) (multiply_good _ _),multiply_value,multiply_value,fromNat_value,fromNat_value]

def wholeRest (a:Fraction):S×Fraction :=
  let qr:=dividePositive a.1 a.2
  (qr.1,normalize (fromNat qr.2) a.2)

theorem wholeRest_spec (a:Fraction)(ha:Canonical a):
    Good (wholeRest a).1 ∧ Canonical (wholeRest a).2 ∧
      value (wholeRest a).1 * (a.2:Int) * ((wholeRest a).2.2:Int)
        + value (wholeRest a).2.1 * (a.2:Int)
      = value a.1 * ((wholeRest a).2.2:Int) := by
  let qr:=dividePositive a.1 a.2
  let f:=normalize (fromNat qr.2) a.2
  have hcan:=normalize_canonical (fromNat qr.2) a.2 ha.2.1
  have hcross:=normalize_cross (fromNat qr.2) a.2 ha.2.1
  have hdiv:=(divide_identity a.1 a.2 ha.2.1).1
  change Good qr.1 ∧ Canonical f ∧ value qr.1 * (a.2:Int) * (f.2:Int) + value f.1 * (a.2:Int) = value a.1*(f.2:Int)
  refine ⟨divide_good _ _,hcan,?_⟩
  change value f.1 * (a.2:Int) = value (fromNat qr.2) * (f.2:Int) at hcross
  rw [fromNat_value] at hcross
  rw [hcross,←Int.add_mul]
  rw [hdiv]

theorem wholeRest_range (a:Fraction)(ha:Canonical a):
    0 ≤ value (wholeRest a).2.1 ∧ value (wholeRest a).2.1 < ((wholeRest a).2.2:Int) := by
  let qr:=dividePositive a.1 a.2
  let r:=qr.2
  let g:=Nat.gcd r a.2
  have hr:r<a.2:=(divide_identity a.1 a.2 ha.2.1).2
  have hg:0<g:=Nat.gcd_pos_of_pos_right r ha.2.1
  have hrg:r/g*g=r:=Nat.div_mul_cancel (Nat.gcd_dvd_left r a.2)
  have hdg:a.2/g*g=a.2:=Nat.div_mul_cancel (Nat.gcd_dvd_right r a.2)
  have hlt:r/g<a.2/g:=Nat.lt_of_mul_lt_mul_right (by rw [hrg,hdg]; exact hr)
  change 0≤value (fromNat (r/g)) ∧ value (fromNat (r/g))<((a.2/g:Nat):Int)
  rw [fromNat_value]
  exact ⟨Int.natCast_nonneg _,Int.ofNat_lt.mpr hlt⟩

theorem wholeRest_floor (a:Fraction)(ha:Canonical a):
    value (wholeRest a).1 = value a.1/(a.2:Int) :=
  (divide_value a.1 a.2 ha.2.1).1

theorem normalize_fixed (a:Fraction)(ha:Canonical a):normalize a.1 a.2=a :=
  canonical_unique _ _ (normalize_canonical a.1 a.2 ha.2.1) ha (normalize_cross a.1 a.2 ha.2.1)

theorem canonical_zero (a:Fraction)(ha:Canonical a)(h:value a.1=0):
    a=(fromNat 0,1) := by
  refine canonical_unique _ _ ha (by simp [Canonical,Good,fromNat,abs]) ?_
  unfold Cross
  simp [h]

theorem abs_zero_iff_value_zero (a:S):abs a=0 ↔ value a=0 := by
  cases a <;> simp [abs,value]

theorem ofTwo_zero_value (n d:S)(h:value d=0):ofTwo n d=none :=
  ofTwo_zero n d ((abs_zero_iff_value_zero d).2 h)

theorem over_zero_value (a b:Fraction)(h:value b.1=0):over a b=none :=
  over_zero a b ((abs_zero_iff_value_zero b.1).2 h)

#print axioms ofTwo_zero_value
#print axioms over_zero_value
#print axioms wholeRest_floor
#print axioms normalize_fixed
#print axioms canonical_zero
#print axioms wholeRest_range
#print axioms normalize_canonical
#print axioms normalize_cross
#print axioms canonical_unique
#print axioms ofTwo_nonzero
#print axioms plus_spec
#print axioms minus_spec
#print axioms times_spec
#print axioms over_spec
#print axioms compare_spec
#print axioms wholeRest_spec
end Fraction647
