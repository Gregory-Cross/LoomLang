import Main696
import Appearance696
import HeightShape692
namespace LoomE4.Poly692Candidate
open LoomE4.Poly682.Final LoomE4.Poly682.Subsets LoomE4.Poly682.Valid LoomE4.Poly682.Arithmetic
open LoomE4.Poly682.Appearance696 LoomE4.Poly682.Height692
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

/-- The actual changed E4 graph: a yes excludes any product of two positive-degree
monic integer polynomials. No bound, field, appearance or source-shape premise
is assumed independently of the run. -/
theorem rawYes696 (x:Value){σ:Schedule}{k:Pair}{o:Outcome}
    (hr:Runs program σ x k o)(hy:o.result=.returned (.nat 1)) :
    ∃ n p a Fp Fm:Nat, ∃ gs:List (Nat×Nat),
      x=.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fsval gs] ∧
      ¬∃ q r, Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r := by
  obtain ⟨n,p,a,Fp,Fm,fs,hx,hm⟩:=mainRunsFacts696 x hr hy
  let H:=coarseNat (sourceA n p a Fp Fm) n
  change Facts696 n p a Fp Fm H fs at hm
  have hm' := hm
  rcases hm' with ⟨_,hp,ha,_,_,hFp,hFm,_,hvalid,_,_⟩
  have hv : LoomE4.Poly682.program.value 12 [.tuple ([]++fs),.nat ([]:List Value).length,.nat (([]:List Value).length+fs.length),
      .nat 0,.nat 1,.nat n,.nat p,.nat (sourceM p a),.nat (sourceT n p a),
      .nat (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1))]=some (.nat 1) := by
    simpa using hvalid
  obtain ⟨gs,hfs,hfacts⟩:=validAll [] fs 0 1 n p (sourceM p a) (sourceT n p a)
    (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) hv
  subst fs
  have hfact : validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1 := by
    simpa using hfacts
  have hheight (q r:List Int)(hf:Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r)
      (hsmall:q.length-1≤n/2):∀ c∈q,-(H:Int)≤c ∧ c≤H := by
    have hh:=coarse_height_from_digits n p a Fp Fm hp ha hFp hFm q r hf hsmall
    simpa [H,coarseNat_eq,Poly685.Height.Bounded] using hh
  exact ⟨n,p,a,Fp,Fm,gs,hx,noFactors696 hm hfact hheight⟩
#print axioms rawYes696
end LoomE4.Poly692Candidate
