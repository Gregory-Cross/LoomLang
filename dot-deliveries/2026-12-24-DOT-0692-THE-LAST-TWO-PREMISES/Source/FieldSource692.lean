import Scalar692
import PrimeField692
namespace LoomE4.Poly682.Appearance692
open LoomE4 LoomE4.Poly682 LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Missing LoomE4.Poly682.Subsets LoomE4.Poly682.Valid LoomE4.Poly682.Arithmetic LoomE4.Poly682.Appearance689
open Poly685
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

/-- Still-open source remainder correspondence; field algebra itself no longer a premise. -/
def TrialSemanticClaim : Prop :=
  ∀ n p a Fp Fm:Nat, ∀ gs:List (Nat×Nat),
    mainFacts n p a Fp Fm (gs.map fval) →
    validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1 →
    ∀ g∈gs,Poly689.IrreducibleMod p (liftPoly (sourceT n p a) g) g.1

def DistinctSemanticClaim : Prop :=
  ∀ n p a Fp Fm:Nat, ∀ gs:List (Nat×Nat),
    mainFacts n p a Fp Fm (gs.map fval) →
    validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1 →
    gs.Pairwise (fun x y=>¬Cong p (liftPoly (sourceT n p a) x) (liftPoly (sourceT n p a) y))

theorem fieldFromSemantic (htrial:TrialSemanticClaim)(hdist:DistinctSemanticClaim):FieldObligation:=by
 intro n p a Fp Fm gs hm hv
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
 have hunit:Poly689.ScalarUnits p:=by
   intro x hx
   obtain ⟨y,hy⟩:=Poly692.actual_prime_units n p a Fp Fm (gs.map fval) hm x hx
   exact ⟨y,by simpa [Int.mul_comm] using hy⟩
 obtain ⟨_,hfs⟩:=factor_facts _ _ _ _ _ _ _ _ _ _ hv
 have hdata:∀ g∈gs,0<g.1 ∧ Poly689.MonicDegree g.1 (liftPoly T g) ∧ Poly689.IrreducibleMod p (liftPoly T g) g.1:=by
   intro g hg
   obtain ⟨hpos,hd⟩:=hfs g hg
   exact ⟨hpos,monic_lift T M g.1 g.2 hT hd,htrial n p a Fp Fm gs hm hv g hg⟩
 have hpair:=hdist n p a Fp Fm gs hm hv
 constructor
 · intro g hg
   exact Poly689.irreducible_prime p (by omega) hunit _ _ (hdata g hg).2.1 (hdata g hg).2.2
 · exact Poly689.pairwise_bezout p (by omega) hunit (liftPoly T) Prod.fst gs hdata hpair

theorem rawYes692 (htrial:TrialSemanticClaim)(hdist:DistinctSemanticClaim)(hheight:TightBoundClaim)
    (x:Value){σ:Schedule}{k:Pair}{o:Outcome}(hr:Runs program σ x k o)(hy:o.result=.returned (.nat 1)):
    ∃ n p a Fp Fm:Nat, ∃ gs:List (Nat×Nat),
      x=.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fsval gs] ∧
      ¬∃ q r,Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r :=
  rawYes689 (fieldFromSemantic htrial hdist) hheight x hr hy
#print axioms fieldFromSemantic
#print axioms rawYes692
end LoomE4.Poly682.Appearance692
