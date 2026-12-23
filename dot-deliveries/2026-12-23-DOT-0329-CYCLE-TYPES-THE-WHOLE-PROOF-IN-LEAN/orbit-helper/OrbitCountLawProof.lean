import TargetReduction
import BlocksCount
import MappedCount
namespace Construct
theorem orbit_count_law : OrbitCountLaw := by
  intro n p hp m hm
  rw [mapped_count_filter]
  have h := period_count_lengths n p m hp hm
  have hc : (cycleType p).count m = (periodReps n p m).length := by
    unfold cycleType
    rw [mapped_count_filter]
    rw [hp.1]
    rfl
  change (periodLabels n p m).length=m*(cycleType p).count m
  rw [hc]
  exact h
#print axioms orbit_count_law
end Construct
