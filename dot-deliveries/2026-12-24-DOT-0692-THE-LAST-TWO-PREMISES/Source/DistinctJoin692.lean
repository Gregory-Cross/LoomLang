import FieldSource692
import Distinct692
namespace LoomE4.Poly682.Appearance692
open LoomE4 LoomE4.Poly682 LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Missing LoomE4.Poly682.Subsets LoomE4.Poly682.Valid LoomE4.Poly682.Arithmetic LoomE4.Poly682.Appearance689
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem radix_big (n p a:Nat)(hp:1<p)(ha:0<a):
    1<sourceT n p a ∧ p≤sourceT n p a ∧ p*p<sourceT n p a:=by
 let M:=sourceM p a
 let T:=sourceT n p a
 have hM:p≤M:=by
   obtain ⟨k,rfl⟩:=Nat.exists_eq_succ_of_ne_zero (by omega:a≠0)
   unfold M sourceM
   rw [Nat.pow_succ,Nat.mul_comm]
   have hpow:0<p^k:=Nat.pow_pos (by omega)
   simpa using Nat.mul_le_mul_left p (show 1≤p^k by omega)
 have hM2:=Nat.mul_le_mul hM hM
 have hT:T=(n+1)*(M*M)+1:=rfl
 have h2:M*M≤(n+1)*(M*M):=by simpa using Nat.mul_le_mul_right (M*M) (show 1≤n+1 by omega)
 have h3:p≤p*p:=by simpa using Nat.mul_le_mul_left p (show 1≤p by omega)
 exact ⟨by omega,by omega,by omega⟩

theorem distinct_join : DistinctSemanticClaim:=by
 intro n p a Fp Fm gs hm hv
 have hp:1<p:=hm.2.1
 have ha:0<a:=hm.2.2.1
 exact Distinct692.valid_pairwise n p (sourceM p a) (sourceT n p a)
    (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs hp (radix_big n p a hp ha).1 hv

theorem rawYesDistinct692 (htrial:TrialSemanticClaim)(hheight:TightBoundClaim)
    (x:Value){σ:Schedule}{k:Pair}{o:Outcome}(hr:Runs program σ x k o)(hy:o.result=.returned (.nat 1)):
    ∃ n p a Fp Fm:Nat, ∃ gs:List (Nat×Nat),
      x=.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fsval gs] ∧
      ¬∃ q r,Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r :=
  rawYes692 htrial distinct_join hheight x hr hy
#print axioms radix_big
#print axioms distinct_join
#print axioms rawYesDistinct692
end LoomE4.Poly682.Appearance692
