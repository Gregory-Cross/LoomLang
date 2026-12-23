import PeakDefs
import LargeCycleAllPeriod
namespace Construct

-- Actual ranked-word orbit under explicit successor, conditional only on
-- the corresponding point subset belonging to the sorted list.
theorem peak_iter_large (parts : List Nat) (m id j k : Nat) (hm:3≤m) (hj:j<m)
    (subset : ∀ p ∈ partPoints m id, p ∈ points parts) :
    iter (peakWord parts) k (pointRank parts (cycleAt m id j)) =
      pointRank parts (cycleAt m id ((j+k)%m)) := by
  induction k with
  | zero =>
    change pointRank parts (cycleAt m id j) = pointRank parts (cycleAt m id ((j+0)%m))
    rw [Nat.add_zero,Nat.mod_eq_of_lt hj]
  | succ k ih =>
    change value (peakWord parts) (iter (peakWord parts) k (pointRank parts (cycleAt m id j))) = _
    rw [ih]
    have hmod : (j+k)%m<m := Nat.mod_lt _ (by omega)
    have hmem := subset _ (cycleAt_mem m id ((j+k)%m) hm hmod)
    rw [value_peak_rank parts _ hmem,successor_cycleAt,phaseNext_cycleAt m id _ hm hmod,Nat.mod_add_mod,Nat.add_assoc]

theorem peak_large_return (parts : List Nat) (m id j : Nat) (hm:3≤m) (hj:j<m)
    (subset : ∀ p ∈ partPoints m id, p ∈ points parts) :
    iter (peakWord parts) m (pointRank parts (cycleAt m id j)) = pointRank parts (cycleAt m id j) := by
  rw [peak_iter_large parts m id j m hm hj subset,Nat.add_mod_right,Nat.mod_eq_of_lt hj]

theorem peak_large_noEarlier (parts : List Nat) (m id j k : Nat) (hm:3≤m) (hj:j<m) (hk:0<k) (hkm:k<m)
    (subset : ∀ p ∈ partPoints m id, p ∈ points parts) :
    iter (peakWord parts) k (pointRank parts (cycleAt m id j)) ≠ pointRank parts (cycleAt m id j) := by
  rw [peak_iter_large parts m id j k hm hj subset]
  intro h
  have hmod : (j+k)%m<m := Nat.mod_lt _ (by omega)
  have ha := subset _ (cycleAt_mem m id ((j+k)%m) hm hmod)
  have hb := subset _ (cycleAt_mem m id j hm hj)
  have hr : pointRank0 parts (cycleAt m id ((j+k)%m)) = pointRank0 parts (cycleAt m id j) := Nat.succ.inj h
  have he := rank0_injective parts _ _ ha hb hr
  have e := cycleAt_inj m id ((j+k)%m) j hmod hj he
  by_cases hs : j+k<m
  · rw [Nat.mod_eq_of_lt hs] at e; omega
  · have hs' : m≤j+k := by omega
    have ht : j+k-m<m := by omega
    rw [Nat.mod_eq_sub_mod hs',Nat.mod_eq_of_lt ht] at e
    omega
#print axioms peak_iter_large
#print axioms peak_large_return
#print axioms peak_large_noEarlier
end Construct
