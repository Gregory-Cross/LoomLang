import Facts696
namespace LoomE4.Poly682.Appearance696
open LoomE4 LoomE4.Poly682 LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Missing LoomE4.Poly682.Subsets LoomE4.Poly682.Packed LoomE4.Poly682.CenterJoin LoomE4.Poly682.Valid
open LoomE4.Poly682.Arithmetic LoomE4.Poly682.Appearance689 LoomE4.Poly682.Appearance692 LoomE4.Poly682.Guards LoomE4.Poly682.SubsetJoin
open Poly685
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
theorem packedFromValid696 (n p a Fp Fm H:Nat)(gs chosen:List (Nat×Nat))
    (hm:Facts696 n p a Fp Fm H (gs.map fval))
    (hv:validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1)
    (hc:Subsets.Choice gs chosen):
    let T:=sourceT n p a
    let M:=sourceM p a
    let z:=selected T M 0 1 chosen
    z.1=(chosen.map Prod.fst).sum ∧
    Poly685.Cong M (liftPoly T z) (productPoly T chosen):=by
 dsimp
 let T:=sourceT n p a
 let M:=sourceM p a
 have hT:T=(n+1)*(M*M)+1:=rfl
 have hp:2≤p:=hm.2.1
 have ha:0<a:=hm.2.2.1
 have hM:1<M:=Nat.one_lt_pow (by omega) (by omega)
 have hMT:M≤T:=by
   have h1:M≤M*M:=by simpa using Nat.mul_le_mul_left M (show 1≤M by omega)
   have h2:M*M≤(n+1)*(M*M):=by simpa using Nat.mul_le_mul_right (M*M) (show 1≤n+1 by omega)
   omega
 have hinit:pack T (lower 1 T 1)=1:=by simp [lower,pack,Nat.mod_eq_of_lt (show 1<T by omega)]
 obtain ⟨hs,hf⟩:=factor_facts _ _ _ _ _ _ _ _ _ _ hv
 have hh:=selected_sum_le hc
 have hmemb:=choice_mem hc
 obtain ⟨_,hcong⟩:=selected_packed n T M hM hMT hT 0 1 chosen (by omega)
   hinit (initialResidues _ _ hM hMT) (fun g hg=>hf g (hmemb g hg))
 have hi:=init_poly T (by omega)
 change Cong M (liftPoly T (selected T M 0 1 chosen)) (prodCoeff (coeffs (lowDigits 1 T 1)) (productPoly T chosen)) at hcong
 rw [hi] at hcong
 change Cong M (liftPoly T (selected T M 0 1 chosen)) (prodCoeff Poly689.onePoly (productPoly T chosen)) at hcong
 rw [Poly689.prod_one_left] at hcong
 exact ⟨by simpa using degree_selected T M 0 1 chosen,hcong⟩
theorem actual_mod_product696 (n p a Fp Fm H:Nat)(gs:List (Nat×Nat))
    (hm:Facts696 n p a Fp Fm H (gs.map fval))
    (hv:validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1):
    Cong (sourceM p a) (coeffs (fcoeff Fp Fm (sourceT n p a) (n+1))) (productPoly (sourceT n p a) gs):=by
 let T:=sourceT n p a
 let M:=sourceM p a
 have hp:2≤p:=hm.2.1
 have ha:0<a:=hm.2.2.1
 have hM:1<M:=Nat.one_lt_pow (by omega) (by omega)
 have hMT:M≤T:=by
   have h1:M≤M*M:=by simpa using Nat.mul_le_mul_left M (show 1≤M by omega)
   have h2:M*M≤(n+1)*(M*M):=by simpa using Nat.mul_le_mul_right (M*M) (show 1≤n+1 by omega)
   have hT:T=(n+1)*(M*M)+1:=rfl
   omega
 obtain ⟨_,hc⟩:=packedFromValid696 n p a Fp Fm H gs gs hm hv (all_choice gs)
 have hh:=valid_target _ n p M T _ _ 0 0 1 hv
 change Cong M (liftPoly T (selected T M 0 1 gs)) (productPoly T gs) at hc
 rw [hh] at hc
 exact Poly689.cong_trans (sub_encoding_cong Fp Fm T M (n+1) (by omega) hMT) hc

theorem field696 (n p a Fp Fm H:Nat)(gs:List (Nat×Nat))
    (hm:Facts696 n p a Fp Fm H (gs.map fval))
    (hv:validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1):
    (∀ g∈gs,Poly689.PrimeMonic p (liftPoly (sourceT n p a) g) g.1) ∧
    gs.Pairwise (fun x y=>Poly689.BezoutMod p (liftPoly (sourceT n p a) x) (liftPoly (sourceT n p a) y)):=by
 let M:=sourceM p a
 let T:=sourceT n p a
 have hp:2≤p:=hm.2.1
 have ha:0<a:=hm.2.2.1
 obtain ⟨hT,hpT,hbig⟩:=positive_radix n p a (by omega) ha
 have hprime:program.value 6 [.nat p,.nat 2]=some (.nat 1):=hm.2.2.2.1
 have hunit:Poly689.ScalarUnits p:=by
   intro x hx
   obtain ⟨y,hy⟩:=Poly692.scalar_unit p ⟨hp,primeTrial p 2 (by decide) hprime⟩ x hx
   exact ⟨y,by simpa [Int.mul_comm] using hy⟩
 obtain ⟨_,hfs⟩:=factor_facts _ _ _ _ _ _ _ _ _ _ hv
 have hdata:∀ g∈gs,0<g.1 ∧ Poly689.MonicDegree g.1 (liftPoly T g) ∧ Poly689.IrreducibleMod p (liftPoly T g) g.1:=by
   intro g hg
   obtain ⟨hpos,hd⟩:=hfs g hg
   obtain ⟨_,hirr⟩:=source_irreduc_calls _ _ _ _ _ _ _ _ _ _ hv g hg
   have hmono:=monic_lift T M g.1 g.2 hT hd
   exact ⟨hpos,hmono,Canon692.actual_trial_irreducible g.2 T p g.1 (by omega) hpT hbig hmono hirr⟩
 have hpair:=Distinct692.valid_pairwise n p M T
    (subCode Fp Fm T M (n+1)) gs (by omega) hT hv
 constructor
 · intro g hg
   exact Poly689.irreducible_prime p (by omega) hunit _ _ (hdata g hg).2.1 (hdata g hg).2.2
 · exact Poly689.pairwise_bezout p (by omega) hunit (liftPoly T) Prod.fst gs hdata hpair

theorem actual_lift696 (n p a Fp Fm H:Nat)(gs:List (Nat×Nat))(q r:List Int)
    (hm:Facts696 n p a Fp Fm H (gs.map fval))
    (hv:validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1)
    (hf:Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r)
    (hsize:q.length≤r.length):
    ∃ chosen:List (Nat×Nat), Subsets.Choice gs chosen ∧
      (selected (sourceT n p a) (sourceM p a) 0 1 chosen).1=q.length-1 ∧
      0<q.length-1 ∧ 2*(q.length-1)≤n ∧
      Cong (sourceM p a) (coeffs q)
        (liftPoly (sourceT n p a) (selected (sourceT n p a) (sourceM p a) 0 1 chosen)):=by
 let M:=sourceM p a
 let T:=sourceT n p a
 have hp:2≤p:=hm.2.1
 have ha:0<a:=hm.2.2.1
 have hM:1<M:=Nat.one_lt_pow (by omega) (by omega)
 have hT:1<T:=by
   have h1:M≤M*M:=by simpa using Nat.mul_le_mul_left M (show 1≤M by omega)
   have h2:M*M≤(n+1)*(M*M):=by simpa using Nat.mul_le_mul_right (M*M) (show 1≤n+1 by omega)
   have hh:T=(n+1)*(M*M)+1:=rfl
   omega
 obtain ⟨hdeg,hfs⟩:=factor_facts _ _ _ _ _ _ _ _ _ _ hv
 have hmonic : ∀ g∈gs,Poly689.MonicDegree g.1 (liftPoly T g):=by
   intro g hg
   exact monic_lift T M g.1 g.2 hT (hfs g hg).2
 have hq:Poly689.MonicDegree (q.length-1) (coeffs q):=monic_list q hf.1.2
 have hr:Poly689.MonicDegree (r.length-1) (coeffs r):=monic_list r hf.2.1.2
 have he:prodCoeff (coeffs q) (coeffs r)=coeffs (fcoeff Fp Fm T (n+1)):=funext hf.2.2
 have hc:=actual_mod_product696 n p a Fp Fm H gs hm hv
 change Cong M (coeffs (fcoeff Fp Fm T (n+1))) (productPoly T gs) at hc
 rw [←he,product_bridge] at hc
 have hprod:Poly689.MonicDegree (q.length-1+(r.length-1)) (prodCoeff (coeffs q) (coeffs r)):=Poly689.prod_monic hq hr
 have hprod2:=Poly689.product_monic (liftPoly T) Prod.fst gs hmonic
 have hds:(gs.map Prod.fst).sum=n:=by omega
 rw [hds] at hprod2
 have hdegree:=Poly689.monic_degree_unique (by omega : (1:Int)<M) hprod hprod2 hc
 obtain ⟨hprime,hbez⟩:=field696 n p a Fp Fm H gs hm hv
 have hc' : Cong ((p:Int)^a) (prodCoeff (coeffs q) (coeffs r)) (Poly689.product (liftPoly T) gs):=by
   simpa [M,sourceM] using hc
 obtain ⟨ys,zs,hs,hy,hz,hqy,hrz⟩:=Poly689.grouping_lift_pairwise p a (by omega) ha (liftPoly T) Prod.fst gs hmonic hprime hbez (coeffs q) (coeffs r) (q.length-1) (r.length-1) hq hr hc'
 have hchoice:=split_to_choice hs
 obtain ⟨hdegreeY,hcongY⟩:=packedFromValid696 n p a Fp Fm H gs ys hm hv hchoice
 have hqy':Cong M (coeffs q) (productPoly T ys):=by simpa [M,sourceM,product_bridge] using hqy
 have hcong:Cong M (coeffs q) (liftPoly T (selected T M 0 1 ys)):=Poly689.cong_trans hqy' (Poly689.cong_symm hcongY)
 have hpos:0<q.length-1:=by have :=hf.1.1;omega
 refine ⟨ys,hchoice,?_,hpos,?_,hcong⟩
 · omega
 · omega

theorem sourceResidues696 (n p a Fp Fm H:Nat)(gs chosen:List (Nat×Nat))
    (hm:Facts696 n p a Fp Fm H (gs.map fval)):
    let T:=sourceT n p a
    let M:=sourceM p a
    let z:=selected T M 0 1 chosen
    ∀ c∈lower z.2 T (z.1+1),c<M := by
 dsimp
 rcases hm with ⟨hn,hp,ha,_,_,_,_,_,_,_,_⟩
 have hM:1<sourceM p a:=by
   unfold sourceM
   exact Nat.one_lt_pow (by omega) (by omega)
 have hMT:sourceM p a≤sourceT n p a:=by
   unfold sourceT
   have h1:sourceM p a≤sourceM p a*sourceM p a:=by
     simpa using Nat.mul_le_mul_left (sourceM p a) (show 1≤sourceM p a by omega)
   have h2:sourceM p a*sourceM p a≤(n+1)*(sourceM p a*sourceM p a):=by
     simpa using Nat.mul_le_mul_right (sourceM p a*sourceM p a) (show 1≤n+1 by omega)
   omega
 exact selectedResidues _ _ _ _ chosen (by omega) hMT (initialResidues _ _ hM hMT)

theorem source_N696 (n p a Fp Fm H:Nat)(fs:List Value)
    (hm:Facts696 n p a Fp Fm H fs):
    evalI (B696 n p a Fp Fm H) (fcoeff Fp Fm (sourceT n p a) (n+1))=(N696 n p a Fp Fm H:Int):=by
 rw [fcoeff_eval]
 rcases hm with ⟨_,_,_,_,_,_,_,_,_,hxy,_⟩
 unfold N696
 have hh : evaluateCode Fm (sourceT n p a) (B696 n p a Fp Fm H) (n+1)≤
    evaluateCode Fp (sourceT n p a) (B696 n p a Fp Fm H) (n+1):=Nat.le_of_lt hxy
 omega

theorem candidate696 (n p a Fp Fm H:Nat)(gs chosen:List (Nat×Nat))(q r:List Int)
  (hm:Facts696 n p a Fp Fm H (gs.map fval))
  (hf:Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r)
  (hc:Subsets.Choice gs chosen)
  (hd:(selected (sourceT n p a) (sourceM p a) 0 1 chosen).1=q.length-1)
  (hbound:∀ c∈q,-(H:Int)≤c ∧ c≤H)
  (hcong:Cong (sourceM p a) (coeffs q) (liftPoly (sourceT n p a) (selected (sourceT n p a) (sourceM p a) 0 1 chosen))):
  let z:=selected (sourceT n p a) (sourceM p a) 0 1 chosen
  goodDigits z.2 (sourceT n p a) (sourceM p a) H (z.1+1) ∧
  signedEval z.2 (sourceT n p a) (sourceM p a) (B696 n p a Fp Fm H) (z.1+1) ∣ (N696 n p a Fp Fm H:Int):=by
 let T:=sourceT n p a
 let M:=sourceM p a
 let B:=B696 n p a Fp Fm H
 let z:=selected T M 0 1 chosen
 have hlen:z.1+1=q.length:=by
   have hq:=hf.1.1
   change z.1=q.length-1 at hd
   omega
 have hres:=sourceResidues696 n p a Fp Fm H gs chosen hm
 have hres' : ∀ c∈lower z.2 T q.length,c<M:=by
   rw [←hlen]; exact hres
 have hH:2*H<M:=by
   rcases hm with ⟨_,_,_,_,_,_,_,hh,_,_,_⟩
   exact hh
 have hcong' : Poly685.Cong M (Poly685.coeffs q) (Poly685.coeffs (lowDigits z.2 T q.length)):=by
   rw [←hlen]
   exact hcong
 obtain ⟨hg,he⟩:=centered_eval z.2 T M H B q hH hres' hbound hcong'
 have hn:=source_N696 n p a Fp Fm H (gs.map fval) hm
 have hp:=factors_eval (B:Int) _ q r hf
 have hv:evalI B q∣(N696 n p a Fp Fm H:Int):=⟨evalI B r,hn.symm.trans hp⟩
 rw [←he] at hv
 rw [←hlen] at hg hv
 exact ⟨hg,hv⟩
theorem noFactors696 {n p a Fp Fm H:Nat} {gs:List (Nat×Nat)}
    (hm:Facts696 n p a Fp Fm H (gs.map fval))
    (hv:validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1)
    (hheight:∀ q r,Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r→q.length-1≤n/2→∀ c∈q, -(H:Int)≤c ∧ c≤H):
    ¬∃ q r,Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r:=by
  have small (q r:List Int) (hf:Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r)
      (hsize:q.length≤r.length):False:=by
    obtain ⟨chosen,hc,hd,hpos,hs,hcong⟩:=actual_lift696 n p a Fp Fm H gs q r hm hv hf hsize
    obtain ⟨hb,hdiv⟩:=candidate696 n p a Fp Fm H gs chosen q r hm hf hc hd (hheight q r hf (by omega)) hcong
    rcases hm with ⟨_,_,_,_,_,_,_,_,_,_,hsub⟩
    exact noSubgroupDivides gs chosen n (sourceT n p a) (sourceM p a) H
      (B696 n p a Fp Fm H) (N696 n p a Fp Fm H) hc (by omega) (by omega) hb hdiv (by
      simpa [N696,fsval] using hsub)
  rintro ⟨q,r,hf⟩
  by_cases hsize:q.length≤r.length
  · exact small q r hf hsize
  · exact small r q (factors_comm _ _ _ hf) (by omega)
#print axioms packedFromValid696
#print axioms field696
#print axioms actual_lift696
#print axioms candidate696
#print axioms noFactors696
end LoomE4.Poly682.Appearance696
