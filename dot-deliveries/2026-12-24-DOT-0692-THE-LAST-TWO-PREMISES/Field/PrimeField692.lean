import Ideal692
namespace Poly689
open Poly685

/-- Bézout with q transmits the product's g-divisibility to r. -/
theorem bezout_transfer (p:Int)(g q r rest:Poly)(dr de:Nat)
 (hr:MonicDegree dr r)(hrest:MonicDegree de rest)
 (hb:BezoutMod p g q)(hprod:Cong p (prodCoeff q r) (prodCoeff g rest)):
 ∃ u N,TailZero N u ∧ Cong p r (prodCoeff g u):=by
 obtain ⟨L,K,n,m,hL,hK,hbez⟩:=hb
 let u:=padd (prodCoeff L r) (prodCoeff K rest)
 have hu:=tailzero_add (tailzero_prod hL (monic_tail hr)) (tailzero_prod hK (monic_tail hrest))
 have h:=prod_congr hbez (cong_refl p r)
 rw [prod_add_left,prod_one_left,prod_assoc L g r,prod_swap L g r,prod_assoc K q r] at h
 have hc:=prod_congr (cong_refl p K) hprod
 rw [prod_swap K g rest] at hc
 have hh:=cong_add (cong_refl p (prodCoeff g (prodCoeff L r))) hc
 have he:prodCoeff g u=padd (prodCoeff g (prodCoeff L r)) (prodCoeff g (prodCoeff K rest)):=by simp [u,prod_add_right]
 rw [←he] at hh
 exact ⟨u,_,hu,cong_trans (cong_symm h) hh⟩

/-- Actual irreducible monic prime property modulo p; only scalar inverses,
not polynomial Euclidean axioms, are externally assumed. -/
theorem irreducible_prime (p:Int)(hp:1<p)(hun:ScalarUnits p)(g:Poly)(dg:Nat)
 (hg:MonicDegree dg g)(hirr:IrreducibleMod p g dg):
 PrimeMonic p g dg:=by
 intro q r rest dq dr de hq hr hrest hprod
 rcases irreducible_dichotomy p hp hun g q dg (dq+1) hg hirr (monic_tail hq) with hb|⟨u,hu,hcon⟩
 · obtain ⟨v,N,hv,hr'⟩:=bezout_transfer p g q r rest dr de hr hrest hb hprod
   exact .inr (monic_quotient p hp r g v dr dg N hr hg hv hr')
 · exact .inl (monic_quotient p hp q g u dq dg (dq+1) hq hg hu hcon)

/-- Distinct positive-degree monic irreducibles have a finite modular
Bézout identity, under scalar inverses. -/
theorem distinct_irreducibles_bezout (p:Int)(hp:1<p)(hun:ScalarUnits p)(A B:Poly)(d e:Nat)
 (hd:0<d)(hA:MonicDegree d A)(hB:MonicDegree e B)
 (hiA:IrreducibleMod p A d)(hiB:IrreducibleMod p B e)(hne:¬Cong p A B):
 BezoutMod p A B:=by
 rcases irreducible_dichotomy p hp hun A B d (e+1) hA hiA (monic_tail hB) with hb|⟨q,hq,hcon⟩
 · exact hb
 · obtain ⟨u,k,hu,he,hBu⟩:=monic_quotient p hp B A q e d (e+1) hB hA hq hcon
   have hk:k=0:=by
     apply Classical.byContradiction;intro h
     exact hiB A u d k hd (by omega) he hA hu (cong_symm hBu)
   subst k
   rw [mono_zero_one hu,prod_one_right] at hBu
   exact False.elim (hne (cong_symm hBu))

theorem pairwise_bezout {α:Type}(p:Int)(hp:1<p)(hun:ScalarUnits p)(fac:α→Poly)(degree:α→Nat)(xs:List α)
 (h:∀ x∈xs,0<degree x ∧ MonicDegree (degree x) (fac x) ∧ IrreducibleMod p (fac x) (degree x))
 (hne:xs.Pairwise (fun x y=>¬Cong p (fac x) (fac y))):
 xs.Pairwise (fun x y=>BezoutMod p (fac x) (fac y)):=by
 induction xs with
 | nil=>exact .nil
 | cons x xs ih=>
   obtain ⟨hx,hxm,hxi⟩:=h x (by simp)
   have hh:=List.pairwise_cons.mp hne
   apply List.pairwise_cons.mpr
   refine ⟨?_,ih (fun y hy=>h y (by simp [hy])) hh.2⟩
   intro y hy
   obtain ⟨hy0,hym,hyi⟩:=h y (by simp [hy])
   exact distinct_irreducibles_bezout p hp hun (fac x) (fac y) (degree x) (degree y) hx hxm hym hxi hyi (hh.1 y hy)

theorem field_group_lift {α:Type}(p:Int)(hp:1<p)(hun:ScalarUnits p)(aExp:Nat)(ha:0<aExp)
 (fac:α→Poly)(degree:α→Nat)(xs:List α)
 (h:∀ x∈xs,0<degree x ∧ MonicDegree (degree x) (fac x) ∧ IrreducibleMod p (fac x) (degree x))
 (hne:xs.Pairwise (fun x y=>¬Cong p (fac x) (fac y)))
 (q r:Poly)(dq dr:Nat)(hq:MonicDegree dq q)(hr:MonicDegree dr r)
 (hprod:Cong (p^aExp) (prodCoeff q r) (product fac xs)):
 ∃ ys zs,SplitChoice xs ys zs ∧ (ys.map degree).sum=dq ∧ (zs.map degree).sum=dr ∧
 Cong (p^aExp) q (product fac ys) ∧ Cong (p^aExp) r (product fac zs):=by
 apply grouping_lift_pairwise p aExp hp ha fac degree xs
 · exact fun x hx=>(h x hx).2.1
 · exact fun x hx=>irreducible_prime p hp hun _ _ (h x hx).2.1 (h x hx).2.2
 · exact pairwise_bezout p hp hun fac degree xs h hne
 · exact hq
 · exact hr
 · exact hprod

#print axioms bezout_transfer
#print axioms irreducible_prime
#print axioms distinct_irreducibles_bezout
#print axioms pairwise_bezout
#print axioms field_group_lift
end Poly689
