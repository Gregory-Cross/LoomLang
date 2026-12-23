import WitnessHistogram
import InflatedCount
namespace Construct

theorem witness_period_count (parts:List Nat) (m:Nat) :
    ((labels parts.sum).map (cycleLen (witness parts))).count m=m*parts.count m := by
  rw [(witness_periods_inflated parts).count_eq, inflated_count]

theorem witness_no_zero_cycle (parts:List Nat) (hp:∀ m∈parts,0<m) : 0∉cycleType (witness parts) := by
  intro h
  unfold cycleType at h
  obtain ⟨j,hj,he⟩ := List.mem_map.mp h
  have hj' := (List.mem_filter.mp hj).1
  rw [(witness_permutation parts).1] at hj'
  have hr := (label_mem parts.sum j).mp hj'
  obtain ⟨i,m,hi,hm⟩ := witness_every_label_period parts j hr
  have hpos := hp m (List.mem_of_getElem? hi)
  omega
#print axioms witness_period_count
#print axioms witness_no_zero_cycle
end Construct
