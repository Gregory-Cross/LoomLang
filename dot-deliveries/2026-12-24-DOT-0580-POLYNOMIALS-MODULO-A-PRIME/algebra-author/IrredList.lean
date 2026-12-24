import Shelf.Poly.Division
namespace PolyMath

theorem scale_scale_exact (u v : Nat) (a : List Nat) :
    EqP (scale u (scale v a)) (scale (u*v) a) := by
  intro i; simp [coeff_scale,Nat.mul_assoc]

theorem scale_unit_mod {p u : Nat} (h : u%p=1) (a : List Nat) :
    Congruent p (scale u a) a := by
  intro i
  rw [coeff_scale,Nat.mul_mod u _,h,Nat.one_mul,Nat.mod_mod]

theorem mul_single_exact (u : Nat) (a : List Nat) :
    EqP (mul a [u]) (scale u a) := by
  intro i
  rw [mul_comm_exact a [u] i,coeff_mul,coeff_scale]
  cases i <;> simp [convolution]

def UnitList (p : Nat) (a : List Nat) : Prop := ∃ b, Congruent p (mul a b) [1]

theorem degree_zero_unit {p : Nat} (hp : PrimeInverse.Prime p) {a : List Nat}
    (h : Degree p a 0) : UnitList p a := by
  obtain ⟨u,hu,hu1,hm,hd⟩:=normalize_lead hp h
  have htop : coeff (scale u a) 0%p=1 := by rw [coeff_scale,hu1]
  obtain ⟨d,hdlen,hr,heq⟩:=monic_repr hp.1 hd htop
  have hd0 : d=[] := by simpa using hdlen
  exact ⟨[u],congruent_trans ((mul_single_exact u a).mod p) (by simpa [hd0] using heq)⟩

theorem unit_degree_zero {p : Nat} (hp : PrimeInverse.Prime p) {a : List Nat} {m : Nat}
    (h : Degree p a m) (hu : UnitList p a) : m=0 := by
  obtain ⟨b,hb⟩:=hu
  have hnz : ¬Congruent p b [] := by
    intro hz
    have hh := congruent_trans (congruent_symm hb) (congruent_trans (congruent_mul_right a hz) (mul_zero p a))
    have hd := degree_monic hp.1 []
    exact hd.1 (hh 0)
  obtain ⟨n,hn⟩:=degree_exists b hnz
  have hd := degree_congr hb (degree_mul hp h hn)
  have hone := degree_monic hp.1 []
  have he := degree_unique hd hone
  simp at he
  omega

theorem normal_factorization {p : Nat} (hp : PrimeInverse.Prime p)
    {f a b : List Nat} {m n : Nat} (hf : Monic p f)
    (ha : Degree p a m) (hb : Degree p b n) (h : Congruent p f (mul a b)) :
    ∃ a' b', Monic p a' ∧ Monic p b' ∧ Degree p a' m ∧ Degree p b' n ∧
      Congruent p f (mul a' b') := by
  obtain ⟨u,hu,hu1,hm,hd⟩:=normalize_lead hp ha
  let c:=coeff a m%p
  have huc : (u*c)%p=1 := by
    rw [Nat.mul_mod u c,show c%p=c by simp [c],Nat.mod_eq_of_lt hu]
    rw [Nat.mul_mod u (coeff a m),Nat.mod_eq_of_lt hu] at hu1
    exact hu1
  have hprod : Congruent p (mul (scale u a) (scale c b)) (mul a b) := by
    apply congruent_trans ((mul_scale_left_exact u a (scale c b)).mod p)
    apply congruent_trans (congruent_scale (x:=u) ((mul_scale_right_exact c a b).mod p))
    apply congruent_trans ((scale_scale_exact u c (mul a b)).mod p)
    exact scale_unit_mod huc _
  have heq:=congruent_trans h (congruent_symm hprod)
  have hmb' := monic_quotient hp.1 hm (monic_congr heq hf)
  obtain ⟨k,hk,hk1⟩:=hmb'
  have h1 := degree_congr (congruent_symm h) (degree_mul hp ha hb)
  have h2 := degree_congr (congruent_symm heq) (degree_mul hp hd hk)
  have he := degree_unique h1 h2
  have hkn : k=n := by omega
  exact ⟨scale u a,scale c b,hm,⟨k,hk,hk1⟩,hd,hkn ▸ hk,heq⟩

/-- Actual monic f having no reduced monic divisor of degree at most half:
every factorization has a unit factor. This is the source finite enumeration bridge. -/
theorem no_small_implies_unit {p : Nat} (hp : PrimeInverse.Prime p)
    (f : List Nat) {N : Nat} (hf : Degree p f N) (hm : Monic p f)
    (hsmall : ∀ d : List Nat, 0<d.length → 2*d.length≤N → Reduced p d →
      ¬ Factor p f (d++[1]))
    (a b : List Nat) (h : Congruent p f (mul a b)) :
    UnitList p a ∨ UnitList p b := by
  have ha : ¬Congruent p a [] := by
    intro hzero
    have hz:=congruent_mul hzero b
    exact monic_nonzero hm (congruent_trans h hz)
  have hb : ¬Congruent p b [] := by
    intro hzero
    exact monic_nonzero hm (congruent_trans h (congruent_trans (congruent_mul_right a hzero) (mul_zero p a)))
  obtain ⟨m,hm'⟩:=degree_exists a ha
  obtain ⟨n,hn'⟩:=degree_exists b hb
  by_cases hm0:m=0
  · subst m; exact Or.inl (degree_zero_unit hp hm')
  by_cases hn0:n=0
  · subst n; exact Or.inr (degree_zero_unit hp hn')
  have hdeg:=degree_unique (degree_congr (congruent_symm h) (degree_mul hp hm' hn')) hf
  obtain ⟨a',b',hma',hmb',hda',hdb',heq⟩:=normal_factorization hp hm hm' hn' h
  by_cases hmn:m≤n
  · obtain ⟨m',hm',htop⟩:=hma'
    have hm':m'=m:=degree_unique hm' hda'
    subst m'
    obtain ⟨d,hlen,hr,hcon⟩:=monic_repr hp.1 hda' htop
    have hF: Factor p f (d++[1]) :=
      ⟨b',congruent_trans heq (congruent_trans (mul_comm p a' b') (congruent_mul_right b' hcon))⟩
    exact False.elim (hsmall d (by omega) (by omega) hr hF)
  · obtain ⟨n',hn',htop⟩:=hmb'
    have hn':n'=n:=degree_unique hn' hdb'
    subst n'
    obtain ⟨d,hlen,hr,hcon⟩:=monic_repr hp.1 hdb' htop
    have hF: Factor p f (d++[1]) := ⟨a',congruent_trans heq (congruent_mul_right a' hcon)⟩
    exact False.elim (hsmall d (by omega) (by omega) hr hF)

#print axioms degree_zero_unit
#print axioms unit_degree_zero
#print axioms normal_factorization
#print axioms no_small_implies_unit
end PolyMath
