import PrimeComplete679
namespace LoomE3.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

theorem dvd_diff680 {p x y:Nat} (h:x%p=y%p) : p∣x-y := by
  refine ⟨x/p-y/p,?_⟩
  have hx : x = p*(x/p)+x%p := (Nat.div_add_mod x p).symm
  have hy : y = p*(y/p)+x%p := by rw [h]; exact (Nat.div_add_mod y p).symm
  calc
    x-y = (p*(x/p)+x%p)-(p*(y/p)+x%p) := by omega
    _ = p*(x/p)-p*(y/p) := by omega
    _ = _ := (Nat.mul_sub_left_distrib _ _ _).symm

theorem cancel_residue680 {p a b c:Nat} (hp:PrimeNat p) (ha:¬p∣a)
    (hb:b<p) (hc:c<p) (h:(a*b)%p=(a*c)%p) : b=c := by
  rcases Nat.lt_trichotomy b c with hh|hh|hh
  · have hd:=dvd_diff680 h.symm
    rw [←Nat.mul_sub_left_distrib] at hd
    have hdc: p∣c-b := (prime_dvd_mul hp hd).resolve_left ha
    have hle:=Nat.le_of_dvd (by omega : 0<c-b) hdc
    omega
  · exact hh
  · have hd:=dvd_diff680 h
    rw [←Nat.mul_sub_left_distrib] at hd
    have hdc: p∣b-c := (prime_dvd_mul hp hd).resolve_left ha
    have hle:=Nat.le_of_dvd (by omega : 0<b-c) hdc
    omega

theorem cancel_mod680 {p a b c:Nat} (hp:PrimeNat p) (ha:¬p∣a)
    (h:(a*b)%p=(a*c)%p) : b%p=c%p := by
  have hpp:0<p:=by have:=hp.1;omega
  apply cancel_residue680 hp ha (Nat.mod_lt _ hpp) (Nat.mod_lt _ hpp)
  simpa only [Nat.mul_mod, Nat.mod_mod] using h

theorem nonzero_mod680 {p a b:Nat} (hp:PrimeNat p) (ha:¬p∣a) (hb:¬p∣b) :
    (a*b)%p≠0 := fun h => (prime_dvd_mul hp (Nat.dvd_of_mod_eq_zero h)).elim ha hb

theorem residue_not_dvd680 {p a:Nat} (ha:0<a) (hb:a<p) : ¬p∣a :=
  fun h=>by have:=Nat.le_of_dvd ha h;omega

theorem prodNotDvd680 {p:Nat} (hp:PrimeNat p) (xs:List Nat)
    (h:∀ a∈xs,¬p∣a) : ¬p∣xs.prod := by
  induction xs with
  | nil=>exact not_dvd_one hp
  | cons x xs ih =>
    intro hd
    rcases prime_dvd_mul hp hd with ha|hb
    · exact h x (by simp) ha
    · exact ih (fun a ha=>h a (by simp [ha])) hb

theorem prod_mul_map_mod680 (p a:Nat) (xs:List Nat) :
    ((xs.map fun x=>(a*x)%p).prod)%p = (a^xs.length*xs.prod)%p := by
  induction xs with
  | nil=>simp
  | cons x xs ih =>
    simp only [List.map_cons,List.prod_cons,List.length_cons,Nat.pow_succ]
    have hh : (a * x % p * (List.map (fun x => a*x%p) xs).prod)%p =
        (a*x*(a^xs.length*xs.prod))%p := by
      rw [Nat.mul_mod, Nat.mod_mod, ih, ←Nat.mul_mod]
    rw [hh]
    congr 1
    ac_rfl

theorem fermat680 {p a:Nat} (hp:PrimeNat p)(ha:0<a)(hap:a<p) :
    a^(p-1)%p=1 := by
  have hpp:0<p:=by have:=hp.1;omega
  have hnp:¬p∣a:=residue_not_dvd680 ha hap
  let xs := (List.range p).erase 0
  let ys := xs.map (fun x=>(a*x)%p)
  have hx : ∀ x, x∈xs ↔ 0<x ∧ x<p := by
    intro x
    rw [show xs=(List.range p).erase 0 from rfl,List.Nodup.mem_erase_iff List.nodup_range,List.mem_range]
    omega
  have hn : xs.Nodup := List.Nodup.erase 0 List.nodup_range
  have hsub : ys⊆xs := by
    intro y hy
    obtain ⟨x,hx0,rfl⟩:=List.mem_map.mp hy
    obtain ⟨hxp,hxl⟩:=(hx x).mp hx0
    exact (hx _).mpr ⟨Nat.pos_of_ne_zero (nonzero_mod680 hp hnp (residue_not_dvd680 hxp hxl)),Nat.mod_lt _ hpp⟩
  have hny : ys.Nodup := nodup_map hn (fun x hx0 y hy0 h=>cancel_residue680 hp hnp ((hx x).mp hx0).2 ((hx y).mp hy0).2 h)
  have hlen : ys.length=xs.length := by simp [ys]
  have hrev : xs⊆ys := by
    intro x hxm
    apply Classical.byContradiction
    intro hnm
    have hh:ys⊆xs.erase x:=by
      intro y hy
      have hne:y≠x:=by intro he; subst y; exact hnm hy
      exact (List.mem_erase_of_ne hne).mpr (hsub hy)
    have hle:=hny.length_le_of_subset hh
    rw [List.length_erase_of_mem hxm,hlen] at hle
    have:=List.length_pos_of_mem hxm
    omega
  have hperm:List.Perm ys xs := (List.perm_ext_iff_of_nodup hny hn).mpr (fun x=>⟨fun hx=>hsub hx,fun hx=>hrev hx⟩)
  have hprod:ys.prod=xs.prod:=hperm.prod_nat
  have hh:=prod_mul_map_mod680 p a xs
  change ys.prod%p=(a^xs.length*xs.prod)%p at hh
  rw [hprod] at hh
  have hnp' := prodNotDvd680 hp xs (fun x hxm=>residue_not_dvd680 ((hx x).mp hxm).1 ((hx x).mp hxm).2)
  have he : (xs.prod*1)%p=(xs.prod*a^xs.length)%p := by
    simpa [Nat.mul_comm] using hh
  have hc:=cancel_mod680 hp hnp' he
  have hlenx : xs.length=p-1:=by simp [xs,List.length_erase_of_mem (List.mem_range.mpr hpp)]
  rw [Nat.mod_eq_of_lt (show 1<p by have:=hp.1;omega),hlenx] at hc
  exact hc.symm

/-- Exact order means a least positive annihilating exponent. -/
def Order680 (p a d:Nat) : Prop :=
    0<d ∧ a^d%p=1 ∧ ∀ i,0<i→i<d→a^i%p≠1

theorem order_exists680 {p a:Nat} (hp:PrimeNat p)(ha:0<a)(hap:a<p) :
    ∃ d,Order680 p a d ∧ d∣p-1 := by
  have hf:=fermat680 hp ha hap
  have hN:0<p-1:=by have:=hp.1;omega
  obtain ⟨d,⟨hd,h1⟩,hmin⟩:=least (fun d=>0<d∧a^d%p=1) (p-1) ⟨hN,hf⟩
  exact ⟨d,⟨hd,h1,fun i hi hil h=>hmin i hil ⟨hi,h⟩⟩,
    least_dvd (by have:=hp.1;omega) hd h1 hmin hf⟩

theorem order_iff_dvd680 {p a d t:Nat} (hp:1<p)(h:Order680 p a d) :
    a^t%p=1 ↔ d∣t := by
  constructor
  · exact least_dvd hp h.1 h.2.1 (fun i hi hh=>h.2.2 i hh.1 hi hh.2)
  · rintro ⟨k,rfl⟩
    exact power_multiple hp h.2.1 k

theorem order_power680 {p a d r e:Nat} (hp:1<p)(h:Order680 p a d)(he:0<e)(hr:0<r)
    (hd:d=r*e) : Order680 p (a^r%p) e := by
  have hh : ∀ t, (a^r%p)^t%p=1 ↔ e∣t := by
    intro t
    rw [←Nat.pow_mod,←Nat.pow_mul,order_iff_dvd680 hp h,hd]
    exact Nat.mul_dvd_mul_iff_left hr
  exact ⟨he,(hh e).mpr (Nat.dvd_refl _),fun i hi hlt hz=>by
    have := Nat.le_of_dvd hi ((hh i).mp hz)
    omega⟩

#print axioms fermat680
#print axioms order_exists680
#print axioms order_power680
end LoomE3.ShelfPrime
