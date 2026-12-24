import Proth
namespace LoomE3.ShelfPrime
-- Small positive controls: theorem instantiation, not a trial-division evaluator.
example : PrimeNat 3 := proth 3 1 1 2 (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
example : PrimeNat 13 := proth 13 3 2 2 (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
example : PrimeNat 17 := proth 17 1 4 3 (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
-- Bound k<2^e is essential: n=15 obeys remaining standard checks but is composite.
example : 15=7*2^1+1 ∧ 7%2=1 ∧ ¬ 7<2^1 ∧ 14^((15-1)/2)%15=14 ∧ ¬PrimeNat 15 := by
  refine ⟨by decide,by decide,by decide,by decide,?_⟩
  intro h;have h3:=h.2 3 (by decide);omega
-- The shape check cannot be omitted: fake k,e pass the smallness check for n=15.
example : 1<2^2 ∧ 15≠1*2^2+1 ∧ 14^((15-1)/2)%15=14 ∧ ¬PrimeNat 15 := by
  refine ⟨by decide,by decide,by decide,?_⟩
  intro h;have h3:=h.2 3 (by decide);omega
-- Replacing −1 by merely non-1 is unsound (even with valid Proth shape).
example : 9=1*2^3+1 ∧ 2^((9-1)/2)%9≠1 ∧ 2^((9-1)/2)%9≠8 ∧ ¬PrimeNat 9 := by
  refine ⟨by decide,by decide,by decide,?_⟩
  intro h;have h3:=h.2 3 (by decide);omega
-- Full Fermat congruence alone also accepts composite 9.
example : 9=1*2^3+1 ∧ 8^(9-1)%9=1 ∧ 8^((9-1)/2)%9≠8 ∧ ¬PrimeNat 9 := by
  refine ⟨by decide,by decide,by decide,?_⟩
  intro h;have h3:=h.2 3 (by decide);omega
-- Witness failure is not composite proof: 13 is prime, base1 fails the congruence.
example : PrimeNat 13 ∧ (1:Nat)^((13-1)/2)%13≠12 := by
  exact ⟨proth 13 3 2 2 (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide),by decide⟩
end LoomE3.ShelfPrime
