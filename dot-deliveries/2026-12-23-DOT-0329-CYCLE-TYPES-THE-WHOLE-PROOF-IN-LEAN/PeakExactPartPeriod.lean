import PeakActualPart
import PeakTwoActual
import PointOrigin
namespace Construct

-- Every point allocated to each particular actual input part has first positive return exactly that part's size in peakWord.
-- For m=2 the reversal may pair points from different copy IDs, but all have period2.
theorem peak_exact_part_period (parts : List Nat) (i m : Nat) (hi:parts[i]?=some m)
    (p : Point) (hp:p∈partPoints m i) :
    iter (peakWord parts) m (pointRank parts p) = pointRank parts p ∧
    ∀ k, 0<k → k<m → iter (peakWord parts) k (pointRank parts p) ≠ pointRank parts p := by
  by_cases h0:m=0
  · subst m; contradiction
  by_cases h1:m=1
  · subst m
    have e : p=Point.fixed i := List.mem_singleton.mp hp
    subst p
    refine ⟨peak_actual_fixed parts i hi,?_⟩
    intro k hk hkm
    omega
  by_cases h2:m=2
  · subst m
    have hp' := part_subset_points parts i 2 hi p hp
    rw [partPoints_map] at hp
    obtain ⟨j,hj,rfl⟩ := List.mem_map.mp hp
    have ht : negativeTwo (pointAt 2 i j) = true := by rfl
    have ht' : pointAt 2 i j∈orderedTwos parts := List.mem_filter.mpr ⟨hp',ht⟩
    have hh := peak_actual_two parts _ ht'
    refine ⟨hh.1,?_⟩
    intro k hk hkm
    have e:k=1 := by omega
    subst k
    exact hh.2
  · have h3 : 3≤m := by omega
    obtain ⟨j,hj,rfl⟩ := partPoints_large_covered m i h3 p hp
    exact peak_actual_large parts i m j hi h3 hj
#print axioms peak_exact_part_period
end Construct
