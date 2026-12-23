import LargeCyclePeriod
import LargeCycleMembership
namespace Construct
open SignedOrder

theorem large_return_each (m id j : Nat) (hm : 3≤m) (hj : j<m) :
    SignedOrder.iterate phaseNext m (cycleAt m id j) = cycleAt m id j := by
  rw [phase_iter m id j m hm hj,Nat.add_mod_right,Nat.mod_eq_of_lt hj]

theorem large_noEarlier_each (m id j k : Nat) (hm : 3≤m) (hj : j<m) (hk : 0<k) (hkm:k<m) :
    SignedOrder.iterate phaseNext k (cycleAt m id j) ≠ cycleAt m id j := by
  rw [phase_iter m id j k hm hj]
  intro h
  have e := cycleAt_inj m id ((j+k)%m) j (Nat.mod_lt _ (by omega)) hj h
  by_cases hs : j+k<m
  · rw [Nat.mod_eq_of_lt hs] at e
    omega
  · have hs' : m ≤ j+k := by omega
    have ht : j+k-m<m := by omega
    rw [Nat.mod_eq_sub_mod hs',Nat.mod_eq_of_lt ht] at e
    omega

theorem every_large_point_period (m id : Nat) (hm:3≤m) (p:Point) (hp:p∈partPoints m id) :
    SignedOrder.iterate phaseNext m p = p ∧
    ∀ k, 0<k → k<m → SignedOrder.iterate phaseNext k p ≠ p := by
  obtain ⟨j,hj,rfl⟩ := partPoints_large_covered m id hm p hp
  exact ⟨large_return_each m id j hm hj, fun k hk hkm => large_noEarlier_each m id j k hm hj hk hkm⟩
#print axioms large_return_each
#print axioms large_noEarlier_each
#print axioms every_large_point_period
end Construct
