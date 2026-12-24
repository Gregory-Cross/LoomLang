import Canonical
import Shelf.Poly.Subtraction
namespace PolyMath
open EuclidPrime SubsetDegrees

def subQ {p:Nat} (a b:P p) : P p := mk p (subN p a.val b.val)
theorem sub_mk {p:Nat} (a b:List Nat) : subQ (mk p a) (mk p b)=mk p (subN p a b) :=
  mk_eq.mpr (congruent_sub (congruent_symm (normal_congruent p a)) (congruent_symm (normal_congruent p b)))
theorem add_sub_leftQ {p:Nat} (hp:0<p) (a b:P p) : subQ (addQ a b) a=b := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  rw [add_mk,sub_mk]
  exact mk_eq.mpr (add_sub_left hp a b)
theorem mul_subQ {p:Nat} (hp:0<p) (a b c:P p) : mulQ a (subQ b c)=subQ (mulQ a b) (mulQ a c) := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  obtain ⟨c,rfl⟩:=mk_surj c
  repeat first | rw [sub_mk] | rw [mul_mk]
  exact mk_eq.mpr (mul_sub hp a b c)

/-- Actual canonical coefficient-polynomial instance. All Euclid fields
    discharged: no polynomial ring axioms added. -/
def euclid {p:Nat} (hp:PrimeInverse.Prime p) : Euclid (P p) :=
  { zero:=zeroQ p, one:=oneQ p, add:=addQ,sub:=subQ,mul:=mulQ,deg:=degQ
    mul_comm:=mul_commQ, mul_assoc:=mul_assocQ, mul_one:=mul_oneQ,mul_zero:=mul_zeroQ
    add_zero:=add_zeroQ,mul_add:=mul_addQ,mul_sub:=mul_subQ (by have:=hp.1;omega)
    add_sub_left:=add_sub_leftQ (by have:=hp.1;omega)
    division:=divisionQ hp }
def domain {p:Nat} (hp:PrimeInverse.Prime p) : MonicDomain (P p) :=
  { R:=euclid hp,monic:=monicQ,monic_one:=monic_oneQ hp.1,
    monic_mul:=monic_mulQ hp.1,monic_quotient:=monic_quotientQ hp.1,
    cancel_left:=cancel_leftQ hp.1,degree_mul:=degree_mulQ hp,degree_one:=degree_oneQ hp.1 }

theorem mul_scalar (p u:Nat) (a:List Nat) : Congruent p (mul a [u]) (scale u a) := by
  intro i
  have h:=mul_comm_exact a [u] i
  rw [h,coeff_mul_cons,coeff_scale]
  cases i <;> simp [coeff,mul]
  
theorem degree_monic_list {p:Nat} (hp:1<p) (a:List Nat) (hn:a≠[])
    (hl:a.getLastD 0=1) : Degree p a (a.length-1) := by
  refine ⟨?_,?_⟩
  · rw [coeff_last _ hn,hl,Nat.mod_eq_of_lt hp]; decide
  · intro i hi
    have hlen : a.length≤i := by omega
    rw [coeff_ge_length hlen,Nat.zero_mod]
theorem monic_list {p:Nat} (hp:1<p) (a:List Nat) (hn:a≠[]) (hl:a.getLastD 0=1) :
    Monic p a :=
  ⟨a.length-1,degree_monic_list hp a hn hl,by rw [coeff_last _ hn,hl,Nat.mod_eq_of_lt hp]⟩

theorem nonzero_mk {p:Nat} {a:List Nat} : mk p a ≠ zeroQ p ↔ ¬Congruent p a [] := by
  change (¬mk p a=mk p []) ↔ ¬Congruent p a []
  exact not_congr mk_eq
theorem degree_nonzeroQ {p:Nat} (hp:0<p) (a:P p) (ha:a≠zeroQ p) :
    Degree p a.val (degQ a) := by
  have hne : ¬Congruent p a.val [] := fun h=>ha ((mk_val a).symm.trans (mk_eq.mpr h))
  have hd := degree_normal hp hne
  simpa only [a.property,degQ] using hd
theorem deg_mul_nonzeroQ {p:Nat} (hp:PrimeInverse.Prime p) (a b:P p)
    (ha:a≠zeroQ p) (hb:b≠zeroQ p) :
    degQ (mulQ a b)=degQ a+degQ b := by
  have hp0 : 0<p := by have:=hp.1;omega
  exact deg_mk hp0 (degree_mul hp (degree_nonzeroQ hp0 a ha) (degree_nonzeroQ hp0 b hb))

theorem unit_if_degree_zero {p:Nat} (hp:PrimeInverse.Prime p) (a:P p)
    (hn:a≠zeroQ p) (hd:degQ a=0) : Unit (euclid hp) a := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨n,u,d,_,hlen,_,hdeg,he⟩:=normalize_nonzero hp ((nonzero_mk).mp hn)
  have hn0 : n=0 := by
    have h := deg_mk (by have:=hp.1;omega) hdeg
    omega
  have hd0 : d=[] := List.length_eq_zero_iff.mp (hlen.trans hn0)
  subst d
  refine ⟨mk p [u],?_⟩
  change mulQ (mk p a) (mk p [u])=oneQ p
  rw [mul_mk,oneQ]
  exact mk_eq.mpr (congruent_trans (mul_scalar p u a) he)

theorem not_unit_pos_degree {p:Nat} (hp:PrimeInverse.Prime p) (a:P p)
    (ha:0<degQ a) : ¬Unit (euclid hp) a := by
  intro h
  obtain ⟨u,hu⟩:=h
  change mulQ a u=oneQ p at hu
  have hone : oneQ p≠zeroQ p := by
    exact (nonzero_mk).mpr (fun h0=>monic_nonzero (monic_literal hp.1 []) h0)
  have hna : a≠zeroQ p := by
    intro h
    rw [h,mul_commQ,mul_zeroQ] at hu
    exact hone hu.symm
  have hnu : u≠zeroQ p := by
    intro h
    rw [h,mul_zeroQ] at hu
    exact hone hu.symm
  have hdeg:=deg_mul_nonzeroQ hp a u hna hnu
  rw [hu,degree_oneQ hp.1] at hdeg
  omega

/-- Normalize a nonzero factor b and absorb the inverse scalar into c. -/
theorem monic_associate_factor {p:Nat} (hp:PrimeInverse.Prime p) (b c:List Nat) {n:Nat}
    (hb:Degree p b n) :
    ∃ d:List Nat,d.length=n ∧ Reduced p d ∧ Factor p (mul b c) (d++[1]) := by
  have hb0 : ¬Congruent p b [] := fun h=>hb.1 (h n)
  obtain ⟨m,u,d,hu,hlen,hr,hm,he⟩:=normalize_nonzero hp hb0
  have hmn := degree_unique hm hb
  refine ⟨d,hlen.trans hmn,hr,?_⟩
  have hu0 : 0<u := by
    by_cases hz:u=0
    · subst u
      have h := he d.length
      rw [coeff_scale,Nat.zero_mul,Nat.zero_mod,coeff_append_one,Nat.mod_eq_of_lt hp.1] at h
      contradiction
    · omega
  obtain ⟨v,hv,hinv⟩:=PrimeInverse.inverse hp hu0 hu
  have hrec : Congruent p b (scale v (d++[1])) := by
    apply congruent_trans (b:=scale v (scale u b)) ?_ (congruent_scale he)
    intro i
    rw [coeff_scale,coeff_scale,←Nat.mul_assoc,Nat.mul_mod (v*u) _,Nat.mul_comm v u,hinv,Nat.one_mul,Nat.mod_mod]
  have hh := congruent_mul hrec c
  refine ⟨scale v c,?_⟩
  apply congruent_trans hh
  apply congruent_trans ((mul_scale_left_exact v (d++[1]) c).mod p)
  apply congruent_trans (congruent_symm ((mul_scale_right_exact v (d++[1]) c).mod p))
  exact mul_comm p (d++[1]) (scale v c)

/-- A monic list of positive degree with no reduced monic divisor of
    positive degree at most half is irreducible in the actual Euclidean
    coefficient-polynomial domain. -/
theorem monic_irred_of_noSmall {p:Nat} (hp:PrimeInverse.Prime p) (f:List Nat)
    (hflen:2≤f.length) (hf:f.getLastD 0=1)
    (hsmall:∀d:List Nat,0<d.length→2*d.length≤f.length-1→Reduced p d→¬Factor p f (d++[1])) :
    Irred (euclid hp) (mk p f) := by
  have hfd := degree_monic_list hp.1 f (by intro h; simp [h] at hflen) hf
  have hp0 : 0<p := by have:=hp.1;omega
  have hdegF := deg_mk hp0 hfd
  have hnon : mk p f≠zeroQ p := (nonzero_mk).mpr (fun h=>hfd.1 (h _))
  refine ⟨hnon,not_unit_pos_degree hp _ (by omega),?_⟩
  intro a b he
  change mk p f=mulQ a b at he
  have ha : a≠zeroQ p := by
    intro hz
    rw [hz,mul_commQ,mul_zeroQ] at he
    exact hnon he
  have hb : b≠zeroQ p := by
    intro hz
    rw [hz,mul_zeroQ] at he
    exact hnon he
  by_cases hda:degQ a=0
  · exact .inl (unit_if_degree_zero hp a ha hda)
  by_cases hdb:degQ b=0
  · exact .inr (unit_if_degree_zero hp b hb hdb)
  exfalso
  have hdeg := deg_mul_nonzeroQ hp a b ha hb
  rw [←he] at hdeg
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  rw [mul_mk] at he
  have hdA:=degree_nonzeroQ hp0 (mk p a) ha
  have hdB:=degree_nonzeroQ hp0 (mk p b) hb
  have hA:Degree p a (degQ (mk p a)) := degree_congr (congruent_symm (normal_congruent p a)) hdA
  have hB:Degree p b (degQ (mk p b)) := degree_congr (congruent_symm (normal_congruent p b)) hdB
  by_cases hle:degQ (mk p a) ≤ degQ (mk p b)
  · obtain ⟨d,hlen,hr,q,hq⟩:=monic_associate_factor hp a b hA
    exact hsmall d (by omega) (by omega) hr ⟨q,congruent_trans (mk_eq.mp he) hq⟩
  · obtain ⟨d,hlen,hr,q,hq⟩:=monic_associate_factor hp b a hB
    exact hsmall d (by omega) (by omega) hr ⟨q,congruent_trans (mk_eq.mp he) (congruent_trans (mul_comm p a b) hq)⟩

#print axioms euclid
#print axioms domain
#print axioms monic_irred_of_noSmall
end PolyMath
