import Division689
namespace Poly689
open Poly685

def ScalarUnits (p:Int):Prop:=∀ c:Int,¬p∣c→∃ v:Int,p∣v*c-1
def Finite (a:Poly):Prop:=∃ n,TailZero n a
def IrreducibleMod (p:Int)(a:Poly)(d:Nat):Prop:=
 ∀ u v:Poly,∀ i j:Nat,0<i→0<j→i+j=d→MonicDegree i u→MonicDegree j v→¬Cong p (prodCoeff u v) a

theorem normalize_mod (p:Int)(hun:ScalarUnits p)(f:Poly)(N:Nat)(hf:TailZero N f)
 (hn:∃ i,¬p∣f i):
 ∃ g d v,d<N ∧ MonicDegree d g ∧ Cong p g (pscale v f):=by
 obtain ⟨d,hd,hnd,hmax⟩:=highest_of_nonzero p f N hf hn
 obtain ⟨v,hv⟩:=hun (f d) hnd
 let g:Poly:=fun i=>if i=d then 1 else if d<i then 0 else v*f i
 refine ⟨g,d,v,hd,⟨by simp [g],fun i hi=>by simp [g,show i≠d by omega,hi]⟩,?_⟩
 intro i
 by_cases he:i=d
 · subst i
   simpa [g,pscale,Int.neg_sub,Int.dvd_neg] using Int.dvd_neg.mpr hv
 · by_cases hi:d<i
   · obtain ⟨q,hq⟩:=hmax i hi
     refine ⟨-(v*q),?_⟩
     simp [g,he,hi,pscale,hq];grind
   · simp [g,he,hi,pscale]

theorem monic_not_zero_mod (p:Int)(hp:1<p)(a:Poly)(d:Nat)(ha:MonicDegree d a):
 ¬Cong p a zeroPoly:=by
 intro h
 have hd:p∣(1:Int):=by simpa [ha.1,zeroPoly] using h d
 have hz:=Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hd (by omega)
 omega

theorem prod_high_dvd (p:Int)(a q:Poly)(d j n:Nat)(ha:MonicDegree d a)
 (hq:∀ i,j<i→p∣q i)(hn:d+j<n):p∣prodCoeff a q n:=by
 apply sum_dvd_of_all
 intro i hi
 have hni:=List.mem_range.mp hi
 by_cases h:d<i
 · simp [ha.2 i h]
 · obtain ⟨v,hv⟩:=hq (n-i) (by omega)
   exact ⟨a i*v,by rw [hv];grind⟩

/-- A modular divisor of a monic polynomial has a monic quotient
of exactly the complementary degree, if the submitted quotient is finite.
No Euclidean factorization principle is assumed. -/
theorem monic_quotient (p:Int)(hp:1<p)(A g q:Poly)(a d N:Nat)
 (hA:MonicDegree a A)(hg:MonicDegree d g)(hq:TailZero N q)
 (hc:Cong p A (prodCoeff g q)):
 ∃ r j,MonicDegree j r ∧ d+j=a ∧ Cong p A (prodCoeff g r):=by
 have hnon:∃ i,¬p∣q i:=by
   apply Classical.byContradiction; intro h
   have hzero:Cong p q zeroPoly:=by
     apply (cong_zero_iff p q).2
     intro i;exact Classical.byContradiction (fun hi=>h ⟨i,hi⟩)
   have hprod:=prod_congr (cong_refl p g) hzero
   rw [prod_zero_right] at hprod
   exact monic_not_zero_mod p hp A a hA (cong_trans hc hprod)
 obtain ⟨j,hj,hnd,hmax⟩:=highest_of_nonzero p q N hq hnon
 have hlead:=prod_mod_lead p g q d j hg hmax
 have hAlead:=Int.dvd_add (hc (d+j)) hlead
 have he:A (d+j)-prodCoeff g q (d+j)+(prodCoeff g q (d+j)-q j)=A (d+j)-q j:=by omega
 rw [he] at hAlead
 have ha:d+j=a:=by
   rcases Nat.lt_trichotomy (d+j) a with hlt|heq|hgt
   · have hh:=prod_high_dvd p g q d j a hg hmax hlt
     have hd:=Int.dvd_add (hc a) hh
     have hh':A a-prodCoeff g q a+prodCoeff g q a=A a:=by omega
     rw [hh',hA.1] at hd
     have hz:=Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hd (by omega)
     omega
   · exact heq
   · rw [hA.2 _ hgt,Int.zero_sub,Int.dvd_neg] at hAlead
     exact False.elim (hnd hAlead)
 let r:Poly:=fun i=>if i=j then 1 else if j<i then 0 else q i
 have hr:MonicDegree j r:=⟨by simp [r],fun i hi=>by simp [r,show i≠j by omega,hi]⟩
 have hqr:Cong p q r:=by
   intro i
   by_cases he:i=j
   · subst i
     rw [ha,hA.1] at hAlead
     have hh:=Int.dvd_neg.mpr hAlead
     simpa [r,Int.neg_sub] using hh
   · by_cases hi:j<i
     · simp [r,he,hi,hmax i hi]
     · simp [r,he,hi]
 exact ⟨r,j,hr,ha,cong_trans hc (prod_congr (cong_refl p g) hqr)⟩

#print axioms normalize_mod
#print axioms monic_quotient
end Poly689
