import LargeCycleStep
import OrbitDefs
namespace Construct
open SignedOrder

theorem phase_iter (m id j k : Nat) (hm : 3≤m) (hj : j<m) :
    SignedOrder.iterate phaseNext k (cycleAt m id j) = cycleAt m id ((j+k)%m) := by
  induction k with
  | zero =>
    change cycleAt m id j = cycleAt m id ((j+0)%m)
    rw [Nat.add_zero, Nat.mod_eq_of_lt hj]
  | succ k ih =>
    change phaseNext (SignedOrder.iterate phaseNext k (cycleAt m id j)) = cycleAt m id ((j+(k+1))%m)
    rw [ih, phaseNext_cycleAt m id _ hm (Nat.mod_lt _ (by omega)), Nat.mod_add_mod, Nat.add_assoc]

theorem large_return (m id : Nat) (hm : 3≤m) :
    SignedOrder.iterate phaseNext m (cycleAt m id 0) = cycleAt m id 0 := by
  rw [phase_iter m id 0 m hm (by omega),Nat.zero_add,Nat.mod_self]

theorem large_noEarlier (m id k : Nat) (hm : 3≤m) (hk : 0<k) (hkm:k<m) :
    SignedOrder.iterate phaseNext k (cycleAt m id 0) ≠ cycleAt m id 0 := by
  rw [phase_iter m id 0 k hm (by omega),Nat.zero_add,Nat.mod_eq_of_lt hkm]
  intro h
  have e := cycleAt_inj m id k 0 hkm (by omega) h
  omega
#print axioms phase_iter
#print axioms large_return
#print axioms large_noEarlier
end Construct
