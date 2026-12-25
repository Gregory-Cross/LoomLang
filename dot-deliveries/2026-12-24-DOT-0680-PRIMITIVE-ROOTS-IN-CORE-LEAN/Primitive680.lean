import Order680
import RootCount680

namespace LoomE3.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

theorem primeCoprime680 {q r:Nat} (hq:PrimeNat q)(hn:¬q∣r) : Nat.Coprime q r := by
  rcases hq.2 _ (Nat.gcd_dvd_left q r) with he|he
  · exact he
  · exact False.elim (hn (he ▸ Nat.gcd_dvd_right q r))

theorem power_nonroot680 {p d:Nat} (hp:PrimeNat p)(hd:0<d)(hlt:d<p-1) :
    ∃ a,0<a ∧ a<p ∧ a^d%p≠1 := by
  apply Classical.byContradiction
  intro h
  let xs:=(List.range p).erase 0
  have hx:∀ a,a∈xs ↔ 0<a∧a<p:=by
    intro a
    rw [show xs=(List.range p).erase 0 from rfl,List.Nodup.mem_erase_iff List.nodup_range,List.mem_range]
    omega
  have hr:∀ a∈xs,a<p∧a^d%p=1:=by
    intro a ha
    have hh: a^d%p=1 := by
      apply Classical.byContradiction
      intro hn
      exact h ⟨a,((hx a).mp ha).1,((hx a).mp ha).2,hn⟩
    exact ⟨((hx a).mp ha).2,hh⟩
  have hn:xs.Nodup:=List.Nodup.erase 0 List.nodup_range
  have hl:=roots_one_bound p d hp hd xs hn hr
  have hpp:0<p:=by have:=hp.1;omega
  have hxlen:xs.length=p-1:=by simp [xs,List.length_erase_of_mem (List.mem_range.mpr hpp)]
  omega

theorem primePower_order680 {p q k:Nat} (hp:PrimeNat p)(hq:PrimeNat q)
    (hk:0<k)(hdiv:q^k∣p-1) :
    ∃ a,a<p∧Order680 p a (q^k) := by
  have hN:0<p-1:=by have:=hp.1;omega
  have hq1:1<q:=hq.1
  have hqpow:q∣q^k:=by
    obtain ⟨j,rfl⟩:=Nat.exists_eq_succ_of_ne_zero (by omega:k≠0)
    rw [Nat.pow_succ]
    exact Nat.dvd_mul_left _ _
  have hqN:q∣p-1:=Nat.dvd_trans hqpow hdiv
  have hqt:q*((p-1)/q)=p-1:=Nat.mul_div_cancel' hqN
  have htpos:0<(p-1)/q:=by
    apply Nat.pos_of_ne_zero
    intro he
    simp [he] at hqt
    omega
  have htlt:(p-1)/q<p-1:=by
    have hh:=Nat.mul_lt_mul_of_pos_right hq1 htpos
    rw [hqt] at hh
    simpa using hh
  obtain ⟨a,ha,hap,han⟩:=power_nonroot680 hp htpos htlt
  obtain ⟨d,ho,r,hr⟩:=order_exists680 hp ha hap
  have hqr:¬q∣r:=by
    rintro ⟨t,ht⟩
    have he : p-1=q*(d*t):=by rw [hr,ht];ac_rfl
    have hdt:(p-1)/q=d*t:=Nat.eq_of_mul_eq_mul_left (by omega) (hqt.trans he)
    exact han ((order_iff_dvd680 (by have:=hp.1;omega) ho).mpr ⟨t,hdt⟩)
  have hqD : q^k∣d := ((primeCoprime680 hq hqr).pow_left k).dvd_of_dvd_mul_right (hr ▸ hdiv)
  obtain ⟨e,he⟩:=hqD
  have hepos:0<e:=by
    by_cases hz:e=0
    · simp [hz] at he;have:=ho.1;omega
    · omega
  have hqp:0<q^k:=Nat.pow_pos (by omega)
  exact ⟨a^e%p,Nat.mod_lt _ (by have:=hp.1;omega),
    order_power680 (by have:=hp.1;omega) ho hqp hepos (he.trans (Nat.mul_comm _ _))⟩

theorem order_mul680 {p a b d e:Nat} (hp:1<p)
    (ha:Order680 p a d)(hb:Order680 p b e)(hc:Nat.Coprime d e) :
    Order680 p ((a*b)%p) (d*e) := by
  have hpow : ∀ t, ((a*b)%p)^t%p=(a^t*b^t)%p:=by
    intro t
    rw [←Nat.pow_mod,Nat.mul_pow]
  have hh : ∀ t, ((a*b)%p)^t%p=1 ↔ d*e∣t := by
    intro t
    rw [hpow]
    constructor
    · intro ht
      have hraise:=congrArg (fun z:Nat => z^e%p) ht
      rw [←Nat.pow_mod,Nat.mul_pow,←Nat.pow_mul,←Nat.pow_mul] at hraise
      have he : b^(t*e)%p=1:=(order_iff_dvd680 hp hb).mpr (Nat.dvd_mul_left _ _)
      rw [Nat.mul_mod,he,Nat.mul_one,Nat.mod_mod,Nat.one_pow,Nat.mod_eq_of_lt hp] at hraise
      have hd := hc.dvd_of_dvd_mul_right ((order_iff_dvd680 hp ha).mp hraise)
      have hraise' := congrArg (fun z:Nat => z^d%p) ht
      rw [←Nat.pow_mod,Nat.mul_pow,←Nat.pow_mul,←Nat.pow_mul] at hraise'
      have he' : a^(t*d)%p=1:=(order_iff_dvd680 hp ha).mpr (Nat.dvd_mul_left _ _)
      rw [Nat.mul_mod,he',Nat.one_mul,Nat.mod_mod,Nat.one_pow,Nat.mod_eq_of_lt hp] at hraise'
      have heD := hc.symm.dvd_of_dvd_mul_right ((order_iff_dvd680 hp hb).mp hraise')
      exact hc.mul_dvd_of_dvd_of_dvd hd heD
    · intro ht
      have hd : d∣t:=Nat.dvd_trans (Nat.dvd_mul_right _ _) ht
      have he : e∣t:=Nat.dvd_trans (Nat.dvd_mul_left _ _) ht
      rw [Nat.mul_mod,(order_iff_dvd680 hp ha).mpr hd,(order_iff_dvd680 hp hb).mpr he,Nat.one_mul,Nat.mod_eq_of_lt hp]
  exact ⟨Nat.mul_pos ha.1 hb.1,(hh _).mpr (Nat.dvd_refl _),fun i hi hil hz=>by
    have := Nat.le_of_dvd hi ((hh i).mp hz)
    omega⟩

theorem powers_no_small680 {lo m xs} (h:Powers679 lo m xs) {s:Nat}
    (hs:PrimeNat s)(hle:s≤lo) : ¬s∣m := by
  induction h with
  | nil=>exact not_dvd_one hs
  | @cons lo q k r xs hq hl hk ht ih =>
    intro hd
    rcases prime_dvd_mul hs hd with hd|hd
    · rcases hq.2 _ (prime_dvd_pow hs hd) with he|he
      · have:=hs.1;omega
      · omega
    · exact ih (by omega) hd

theorem powers_order680 {p:Nat}(hp:PrimeNat p){lo m xs}
    (h:Powers679 lo m xs)(hd:m∣p-1) :
    ∃ a,a<p∧Order680 p a m := by
  have hp1:1<p:=hp.1
  induction h with
  | nil =>
    refine ⟨1,hp1,by simp [Order680,Nat.mod_eq_of_lt hp1]; omega⟩
  | @cons lo q k r xs hq hl hk ht ih =>
    have hqdiv : q^k∣p-1:=Nat.dvd_trans (Nat.dvd_mul_right _ _) hd
    have hrdiv : r∣p-1:=Nat.dvd_trans (Nat.dvd_mul_left _ _) hd
    obtain ⟨a,ha,hoa⟩:=primePower_order680 hp hq hk hqdiv
    obtain ⟨b,hb,hob⟩:=ih hrdiv
    have hco:Nat.Coprime (q^k) r:=(primeCoprime680 hq (powers_no_small680 ht hq (by omega))).pow_left k
    exact ⟨(a*b)%p,Nat.mod_lt _ (by omega),order_mul680 hp1 hoa hob hco⟩

theorem primitive680 (p:Nat)(hp:PrimeNat p)(h3:2<p) : Primitive679 p := by
  obtain ⟨xs,hxs⟩:=powers679_exists (p-1) 1 (by omega) (fun q hq _=>hq.1)
  obtain ⟨a,ha,ho⟩:=powers_order680 hp hxs (Nat.dvd_refl _)
  have ha0 : a≠0 := by
    intro he
    have hpow:=ho.2.1
    rw [he,Nat.zero_pow (by omega : 0<p-1),Nat.zero_mod] at hpow
    omega
  have ha1 : a≠1 := by
    intro he
    exact ho.2.2 1 (by omega) (by omega) (by simp [he,Nat.mod_eq_of_lt (show 1<p by omega)])
  exact ⟨a,by omega,ha,ho.2.1,ho.2.2⟩

theorem unconditional_complete680 (n:Nat)(hn:PrimeNat n) :
    ∃ c p,Good n c ∧ Returns program (question n c) yes p :=
  prime_complete679 primitive680 n hn

#print axioms primePower_order680
#print axioms order_mul680
#print axioms powers_order680
#print axioms primitive680
#print axioms unconditional_complete680
end LoomE3.ShelfPrime
