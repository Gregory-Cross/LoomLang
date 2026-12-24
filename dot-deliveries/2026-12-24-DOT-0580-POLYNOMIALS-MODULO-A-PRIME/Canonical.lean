import Normalize
import Shelf.Poly.Algebra
import SubsetDegrees
namespace PolyMath
/-- A canonical finite residue polynomial, not a polynomial function. -/
def P (p:Nat) := {a : List Nat // normal p a=a}
def mk (p:Nat) (a:List Nat) : P p := ⟨normal p a,normal_idem p a⟩
theorem mk_val {p:Nat} (a:P p) : mk p a.val=a := Subtype.ext a.property
theorem mk_surj {p:Nat} (a:P p) : ∃ x:List Nat, a=mk p x := ⟨a.val,(mk_val a).symm⟩
theorem mk_eq {p:Nat} {a b:List Nat} : mk p a=mk p b ↔ Congruent p a b := by
  constructor
  · intro h
    have hh : normal p a=normal p b := congrArg Subtype.val h
    exact congruent_trans (normal_congruent p a) (hh ▸ congruent_symm (normal_congruent p b))
  · intro h
    exact Subtype.ext (normal_eq h)

def zeroQ (p:Nat) : P p := mk p []
def oneQ (p:Nat) : P p := mk p [1]
def addQ {p:Nat} (a b:P p) : P p := mk p (add a.val b.val)
def mulQ {p:Nat} (a b:P p) : P p := mk p (mul a.val b.val)
def degQ {p:Nat} (a:P p) : Nat := a.val.length-1
def monicQ {p:Nat} (a:P p) : Prop := Monic p a.val

theorem add_mk {p:Nat} (a b:List Nat) : addQ (mk p a) (mk p b)=mk p (add a b) := by
  exact mk_eq.mpr (congruent_add (congruent_symm (normal_congruent p a)) (congruent_symm (normal_congruent p b)))
theorem mul_mk {p:Nat} (a b:List Nat) : mulQ (mk p a) (mk p b)=mk p (mul a b) := by
  exact mk_eq.mpr (congruent_mul_both (congruent_symm (normal_congruent p a)) (congruent_symm (normal_congruent p b)))
theorem monic_mk {p:Nat} (a:List Nat) : monicQ (mk p a) ↔ Monic p a := by
  exact ⟨monic_congr (congruent_symm (normal_congruent p a)),monic_congr (normal_congruent p a)⟩

theorem degree_normal {p:Nat} (hp:0<p) {a:List Nat} (ha:¬Congruent p a []) :
    Degree p (normal p a) ((normal p a).length-1) := by
  have hne : normal p a≠[] := by
    intro h
    exact ha (h ▸ normal_congruent p a)
  have htop := normal_last_nonzero a hne
  have hr := normal_reduced hp a
  have hmem : (normal p a).getLastD 0∈normal p a := by
    cases hh:normal p a with
    | nil => exact False.elim (hne hh)
    | cons x xs => simpa [List.getLastD] using List.getLast_mem (l:=x::xs) (by simp)
  refine ⟨?_,?_⟩
  · rw [coeff_last _ hne,Nat.mod_eq_of_lt (hr _ hmem)]
    exact htop
  · intro i hi
    have hlen : (normal p a).length≤i := by omega
    rw [coeff_ge_length hlen,Nat.zero_mod]

theorem deg_mk {p:Nat} (hp:0<p) {a:List Nat} {n:Nat} (h:Degree p a n) : degQ (mk p a)=n := by
  have hne : ¬Congruent p a [] := fun h0=>h.1 (h0 n)
  exact degree_unique (degree_normal hp hne) (degree_congr (normal_congruent p a) h)

theorem degree_of_monic {p:Nat} (hp:0<p) {a:List Nat} (ha:Monic p a) :
    Degree p a (degQ (mk p a)) := by
  obtain ⟨n,hn,_⟩:=ha
  rwa [deg_mk hp hn]

theorem add_zeroQ {p:Nat} (x:P p) : addQ x (zeroQ p)=x := by
  obtain ⟨a,rfl⟩:=mk_surj x
  rw [zeroQ,add_mk]
  exact mk_eq.mpr (fun i=>by simp [coeff_add,coeff])
theorem mul_zeroQ {p:Nat} (x:P p) : mulQ x (zeroQ p)=zeroQ p := by
  obtain ⟨a,rfl⟩:=mk_surj x
  rw [zeroQ,mul_mk]
  exact mk_eq.mpr (mul_zero p a)
theorem mul_oneQ {p:Nat} (x:P p) : mulQ x (oneQ p)=x := by
  obtain ⟨a,rfl⟩:=mk_surj x
  rw [oneQ,mul_mk]
  exact mk_eq.mpr (mul_one p a)
theorem mul_commQ {p:Nat} (x y:P p) : mulQ x y=mulQ y x := by
  obtain ⟨a,rfl⟩:=mk_surj x
  obtain ⟨b,rfl⟩:=mk_surj y
  rw [mul_mk,mul_mk]
  exact mk_eq.mpr (mul_comm p a b)
theorem mul_assocQ {p:Nat} (x y z:P p) : mulQ (mulQ x y) z=mulQ x (mulQ y z) := by
  obtain ⟨a,rfl⟩:=mk_surj x
  obtain ⟨b,rfl⟩:=mk_surj y
  obtain ⟨c,rfl⟩:=mk_surj z
  repeat rw [mul_mk]
  exact mk_eq.mpr (mul_assoc p a b c)
theorem mul_addQ {p:Nat} (x y z:P p) : mulQ x (addQ y z)=addQ (mulQ x y) (mulQ x z) := by
  obtain ⟨a,rfl⟩:=mk_surj x
  obtain ⟨b,rfl⟩:=mk_surj y
  obtain ⟨c,rfl⟩:=mk_surj z
  repeat first | rw [add_mk] | rw [mul_mk]
  exact mk_eq.mpr ((mul_add_right_exact a b c).mod p)

theorem monic_oneQ {p:Nat} (hp:1<p) : monicQ (oneQ p) :=
  (monic_mk [1]).mpr (monic_literal hp [])
theorem monic_mulQ {p:Nat} (hp:1<p) (a b:P p)
    (ha:monicQ a) (hb:monicQ b) : monicQ (mulQ a b) := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  rw [mul_mk,monic_mk]
  exact monic_mul hp ((monic_mk a).mp ha) ((monic_mk b).mp hb)
theorem monic_quotientQ {p:Nat} (hp:1<p) (a b:P p)
    (ha:monicQ a) (hab:monicQ (mulQ a b)) : monicQ b := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  rw [mul_mk,monic_mk] at hab
  exact (monic_mk b).mpr (monic_quotient hp ((monic_mk a).mp ha) hab)
theorem degree_oneQ {p:Nat} (hp:1<p) : degQ (oneQ p)=0 :=
  deg_mk (by omega) (degree_monic hp [])
theorem degree_mulQ {p:Nat} (hp:PrimeInverse.Prime p) (a b:P p)
    (ha:monicQ a) (hb:monicQ b) : degQ (mulQ a b)=degQ a+degQ b := by
  have hp0 : 0<p := by have:=hp.1;omega
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  rw [mul_mk]
  exact deg_mk hp0 (degree_mul hp (degree_of_monic hp0 ((monic_mk a).mp ha)) (degree_of_monic hp0 ((monic_mk b).mp hb)))

theorem cancel_leftQ {p:Nat} (hp:1<p) (a b c:P p) (ha:monicQ a)
    (h:mulQ a b=mulQ a c) : b=c := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  obtain ⟨c,rfl⟩:=mk_surj c
  rw [mul_mk,mul_mk] at h
  obtain ⟨n,hn,ht⟩ := (monic_mk a).mp ha
  obtain ⟨d,_,_,he⟩:= monic_repr hp hn ht
  have h1 : Congruent p (mul (d++[1]) b) (mul (d++[1]) c) :=
    congruent_trans (congruent_mul (congruent_symm he) b)
      (congruent_trans (mk_eq.mp h) (congruent_mul he c))
  exact mk_eq.mpr (monic_cancel_left (by omega) d h1)

-- Turning division by a normalized monic associate into division by b.
theorem mul_associate {p u:Nat} {b d q:List Nat} (h:Congruent p (scale u b) d) :
    Congruent p (mul q d) (mul b (scale u q)) := by
  apply congruent_trans (congruent_mul_right q (congruent_symm h))
  exact congruent_trans ((mul_scale_right_exact u q b).mod p)
    (congruent_trans (congruent_scale (mul_comm p q b)) (congruent_symm ((mul_scale_right_exact u b q).mod p)))

theorem divisionQ {p:Nat} (hp:PrimeInverse.Prime p) (a b:P p) (hb:b≠zeroQ p) :
    ∃ q r, a=addQ (mulQ b q) r ∧ (r=zeroQ p ∨ degQ r<degQ b) := by
  have hp0 : 0<p := by have:=hp.1;omega
  obtain ⟨b,rfl⟩:=mk_surj b
  have hn : ¬Congruent p b [] := fun he=>hb (mk_eq.mpr he)
  obtain ⟨n,u,d,hu,hlen,hrd,hdeg,he⟩:=normalize_nonzero hp hn
  have hdegB : degQ (mk p b)=n := deg_mk hp0 hdeg
  let f := a.val
  have hfa : Reduced p f := by
    change Reduced p a.val
    rw [←a.property]
    exact normal_reduced hp0 _
  have hae : a=mk p f := (mk_val a).symm
  by_cases hd:d=[]
  · subst d
    refine ⟨mk p (scale u f),zeroQ p,?_,.inl rfl⟩
    rw [hae,mul_mk,add_zeroQ]
    exact mk_eq.mpr (congruent_trans (congruent_symm (mul_one p f))
      (mul_associate (q:=f) he))
  · obtain ⟨q,hq⟩:=horner_decomp hp0 d f hd hfa
    let r := remN p d f
    refine ⟨mk p (scale u q),mk p r,?_,?_⟩
    · rw [hae,mul_mk,add_mk]
      exact mk_eq.mpr (congruent_trans hq (congruent_add (mul_associate (q:=q) he) (congruent_refl p r)))
    · by_cases hr:Congruent p r []
      · exact .inl (mk_eq.mpr hr)
      · right
        rw [hdegB]
        have hlen' := normal_length_le p r
        have hrlen : r.length=d.length := rem_length p d f
        have hnonempty : normal p r≠[] := fun h=>hr (h ▸ normal_congruent p r)
        have hpLen : 0<(normal p r).length := by cases hh:normal p r <;> simp_all
        change (normal p r).length-1<n
        omega

#print axioms divisionQ
#print axioms cancel_leftQ
#print axioms degree_mulQ
end PolyMath
