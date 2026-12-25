import Validation689
import Disjoint689
namespace LoomE4.Poly682.Appearance689
open LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Missing LoomE4.Poly682.Subsets LoomE4.Poly682.Packed LoomE4.Poly682.CenterJoin LoomE4.Poly682.Valid
open LoomE4.Poly682.Arithmetic LoomE4.Poly682
open Poly685
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

/-- The remaining field-theoretic issue, stated narrowly at actual validated source.
The prior mathematical Peel and cross-cancellation are now proved from these two facts.
They need the source's divisor trial and pairwise-distinct test interpreted over the prime field;
neither premise is introduced as an axiom. -/
def FieldObligation : Prop :=
  ∀ n p a Fp Fm:Nat, ∀ gs:List (Nat×Nat),
    mainFacts n p a Fp Fm (gs.map fval) →
    validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1 →
    (∀ g∈gs,Poly689.PrimeMonic p (liftPoly (sourceT n p a) g) g.1) ∧
    gs.Pairwise (fun x y=>Poly689.BezoutMod p (liftPoly (sourceT n p a) x) (liftPoly (sourceT n p a) y))

theorem split_to_choice {gs ys zs:List (Nat×Nat)}(h:Poly689.SplitChoice gs ys zs):
    Subsets.Choice gs ys:=by
 induction h with
 | nil=>exact .nil
 | leftC h ih=>exact .takeC ih
 | rightC h ih=>exact .skipC ih

theorem product_bridge (T:Nat)(gs:List (Nat×Nat)):productPoly T gs=Poly689.product (liftPoly T) gs:=by
 induction gs with
 | nil=>rfl
 | cons g gs ih=>simp [productPoly,Poly689.product,ih]

theorem actual_lift (hfield:FieldObligation) : LiftFromValidation:=by
 intro n p a Fp Fm gs q r hm hv hf hsize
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
 have hc:=actual_mod_product n p a Fp Fm gs hm hv
 change Cong M (coeffs (fcoeff Fp Fm T (n+1))) (productPoly T gs) at hc
 rw [←he,product_bridge] at hc
 have hprod:Poly689.MonicDegree (q.length-1+(r.length-1)) (prodCoeff (coeffs q) (coeffs r)):=Poly689.prod_monic hq hr
 have hprod2:=Poly689.product_monic (liftPoly T) Prod.fst gs hmonic
 have hds:(gs.map Prod.fst).sum=n:=by omega
 rw [hds] at hprod2
 have hdegree:=Poly689.monic_degree_unique (by omega : (1:Int)<M) hprod hprod2 hc
 obtain ⟨hprime,hbez⟩:=hfield n p a Fp Fm gs hm hv
 have hc' : Cong ((p:Int)^a) (prodCoeff (coeffs q) (coeffs r)) (Poly689.product (liftPoly T) gs):=by
   simpa [M,sourceM] using hc
 obtain ⟨ys,zs,hs,hy,hz,hqy,hrz⟩:=Poly689.grouping_lift_pairwise p a (by omega) ha (liftPoly T) Prod.fst gs hmonic hprime hbez (coeffs q) (coeffs r) (q.length-1) (r.length-1) hq hr hc'
 have hchoice:=split_to_choice hs
 obtain ⟨hdegreeY,hcongY⟩:=packedFromValid n p a Fp Fm gs ys hm hv hchoice
 have hqy':Cong M (coeffs q) (productPoly T ys):=by simpa [M,sourceM,product_bridge] using hqy
 have hcong:Cong M (coeffs q) (liftPoly T (selected T M 0 1 ys)):=Poly689.cong_trans hqy' (Poly689.cong_symm hcongY)
 have hpos:0<q.length-1:=by have :=hf.1.1;omega
 refine ⟨ys,hchoice,?_,hpos,?_,hcong⟩
 · omega
 · omega

/-- Only two mathematical obligations remain (height and finite-field theorem/source
interpretation). All other source joins now closed, including packed subset coverage. -/
theorem appearance689 (hfield:FieldObligation)(hheight:TightBoundClaim):
    CheckedAppearanceClaim :=
  appearance_join factors_comm (actual_lift hfield) hheight candidateBridge

theorem rawYes689 (hfield:FieldObligation)(hheight:TightBoundClaim)(x:Value)
    {σ:Schedule}{k:Pair}{o:Outcome}(hr:Runs program σ x k o)(hy:o.result=.returned (.nat 1)):
    ∃ n p a Fp Fm:Nat, ∃ gs:List (Nat×Nat),
      x=.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fsval gs] ∧
      ¬∃ q r, Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r :=
  rawYesNoFactors (appearance689 hfield hheight) x hr hy

#print axioms actual_lift
#print axioms appearance689
#print axioms rawYes689
end LoomE4.Poly682.Appearance689
