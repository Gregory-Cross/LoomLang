import PeakLarge
import PartMembership
namespace Construct

-- No subset assumption: the indexed actual input part supplies that membership.
theorem peak_actual_large (parts : List Nat) (i m j : Nat) (h : parts[i]? = some m) (hm:3≤m) (hj:j<m) :
    iter (peakWord parts) m (pointRank parts (cycleAt m i j)) = pointRank parts (cycleAt m i j) ∧
    ∀ k, 0<k → k<m → iter (peakWord parts) k (pointRank parts (cycleAt m i j)) ≠ pointRank parts (cycleAt m i j) := by
  have sub := part_subset_points parts i m h
  exact ⟨peak_large_return parts m i j hm hj sub, fun k hk hkm => peak_large_noEarlier parts m i j k hm hj hk hkm sub⟩

theorem peak_actual_fixed (parts : List Nat) (i : Nat) (h : parts[i]? = some 1) :
    value (peakWord parts) (pointRank parts (.fixed i)) = pointRank parts (.fixed i) := by
  have hfixed : Point.fixed i ∈ partPoints 1 i := List.mem_cons_self
  have hp := part_subset_points parts i 1 h _ hfixed
  rw [value_peak_rank parts _ hp]
  rfl
#print axioms peak_actual_large
#print axioms peak_actual_fixed
end Construct
