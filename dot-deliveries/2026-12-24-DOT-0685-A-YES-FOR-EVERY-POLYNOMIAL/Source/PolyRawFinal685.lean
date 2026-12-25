import PolyMainRaw685
import PolyValid685
import PolyFinal685
namespace LoomE4.Poly682.Final
open LoomE4.Poly682 LoomE4.Poly682.Arithmetic LoomE4.Poly682.Guards LoomE4.Poly682.Subsets
open LoomE4.Poly682.Main LoomE4.Poly682.Valid
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

/-- Exact remaining mathematical appearance obligation, now given not only main guard facts
but all recursive source factor validation facts. It is not a new axiom. -/
def CheckedAppearanceClaim : Prop :=
  ∀ n p a Fp Fm:Nat, ∀ gs:List (Nat×Nat),
    mainFacts n p a Fp Fm (gs.map fval) →
    validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1 →
    Appears n p a Fp Fm gs

/-- Actual raw main positive return sees all the numeric and factor validation conditions and
excludes a monic integer proper factorization, conditional on the explicit mathematical
appearance bridge. No assumption that an untyped raw argument is already a valid certificate. -/
theorem rawYesNoFactors (happearance:CheckedAppearanceClaim) (x:Value)
  {σ:Schedule}{k:Pair}{o:Outcome}
  (hr:Runs program σ x k o) (hy:o.result=.returned (.nat 1)) :
  ∃ n p a Fp Fm:Nat, ∃ gs:List (Nat×Nat),
    x=.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fsval gs] ∧
    ¬∃ q r, Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r := by
  obtain ⟨n,p,a,Fp,Fm,fs,hx,hm⟩:=mainRunsFacts x hr hy
  have hm' := hm
  rcases hm' with ⟨_,_,_,_,_,_,_,_,hvalid,_,_⟩
  have hv : program.value 12 [.tuple ([]++fs),.nat ([]:List Value).length,.nat (([]:List Value).length+fs.length),
      .nat 0,.nat 1,.nat n,.nat p,.nat (sourceM p a),.nat (sourceT n p a),
      .nat (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1))]=some (.nat 1) := by
    simpa [sourceM,sourceT] using hvalid
  obtain ⟨gs,hfs,hfacts⟩:=validAll [] fs 0 1 n p (sourceM p a) (sourceT n p a)
    (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) hv
  subst fs
  have hfact : validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1 := by
    simpa using hfacts
  have happ:=happearance n p a Fp Fm gs hm hfact
  have hr' : Runs program σ (.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fsval gs]) k o := by
    rw [hx] at hr
    exact hr
  refine ⟨n,p,a,Fp,Fm,gs,hx,?_⟩
  exact typedYesNoFactors n p a Fp Fm gs hr' hy (fun _=>happ)
#print axioms rawYesNoFactors
end LoomE4.Poly682.Final
