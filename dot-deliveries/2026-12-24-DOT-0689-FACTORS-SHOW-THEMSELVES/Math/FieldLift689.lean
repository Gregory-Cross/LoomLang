import Bezout689
namespace Poly689
open Poly685
theorem grouping_of_prime_bezout {α:Type}(p:Int)(hp:1<p)(fac:α→Poly)(degree:α→Nat)(xs:List α)
 (hm:∀ x∈xs,MonicDegree (degree x) (fac x))
 (hprime:∀ x∈xs,PrimeMonic p (fac x) (degree x))
 (hbez:∀ ys zs,SplitChoice xs ys zs→BezoutMod p (product fac ys) (product fac zs))
 (q r:Poly)(dq dr:Nat)(hq:MonicDegree dq q)(hr:MonicDegree dr r)
 (hprod:Cong p (prodCoeff q r) (product fac xs)):
 ∃ ys zs,SplitChoice xs ys zs ∧ (ys.map degree).sum=dq ∧ (zs.map degree).sum=dr ∧
 Cong p q (product fac ys) ∧ Cong p r (product fac zs) ∧
 (∀ i,dq≤i→q i=product fac ys i) ∧ (∀ i,dr≤i→r i=product fac zs i) ∧
 Cancellation p (product fac ys) (product fac zs) dq dr:=by
 have hpeel:∀ x∈xs,Peel p (fac x) (degree x):=fun x hx=>peel_from_prime p _ _ (hm x hx) (hprime x hx)
 obtain ⟨ys,zs,hs,hy,hz,hq',hr'⟩:=grouping p hp fac degree xs hm hpeel q r dq dr hq hr hprod
 have hys:=product_monic fac degree ys (fun x hx=>hm x (split_left_mem hs x hx))
 have hzs:=product_monic fac degree zs (fun x hx=>hm x (split_right_mem hs x hx))
 rw [hy] at hys
 rw [hz] at hzs
 exact ⟨ys,zs,hs,hy,hz,hq',hr',monic_same_tail hq hys,monic_same_tail hr hzs,
  cancellation_from_bezout p _ _ dq dr hys hzs (hbez ys zs hs)⟩

/-- Integer/power join: once the two field premises are established,
a congruent product at p^aExp yields the same split at p^aExp. -/
theorem grouping_lift {α:Type}(p:Int)(aExp:Nat)(hp:1<p)(ha:0<aExp)(fac:α→Poly)(degree:α→Nat)(xs:List α)
 (hm:∀ x∈xs,MonicDegree (degree x) (fac x))
 (hprime:∀ x∈xs,PrimeMonic p (fac x) (degree x))
 (hbez:∀ ys zs,SplitChoice xs ys zs→BezoutMod p (product fac ys) (product fac zs))
 (q r:Poly)(dq dr:Nat)(hq:MonicDegree dq q)(hr:MonicDegree dr r)
 (hprod:Cong (p^aExp) (prodCoeff q r) (product fac xs)):
 ∃ ys zs,SplitChoice xs ys zs ∧ (ys.map degree).sum=dq ∧ (zs.map degree).sum=dr ∧
 Cong (p^aExp) q (product fac ys) ∧ Cong (p^aExp) r (product fac zs):=by
 have hmod:Cong p (prodCoeff q r) (product fac xs):=by
   intro i
   have hd:=power_dvd p 1 aExp (by omega)
   have hh:=Int.dvd_trans hd (hprod i)
   simpa [Int.pow_succ] using hh
 obtain ⟨ys,zs,hs,hy,hz,hq',hr',hyt,hzt,hcan⟩:=grouping_of_prime_bezout p hp fac degree xs hm hprime hbez q r dq dr hq hr hmod
 have he:=product_reorder fac hs
 rw [he] at hprod
 obtain ⟨hq'',hr''⟩:=uniqueness p aExp dq dr (by omega) ha (product fac ys) (product fac zs) q r hq' hr' hyt hzt hprod hcan
 exact ⟨ys,zs,hs,hy,hz,hq'',hr''⟩

#print axioms grouping_of_prime_bezout
#print axioms grouping_lift
end Poly689
