import LargeCycleStep
import PointOrigin
import PeakTwoStep
import LargeCycleMembership
namespace Construct

theorem successor_closed (parts : List Nat) (p : Point) (hp:p∈points parts) :
    successor parts p ∈ points parts := by
  obtain ⟨i,m,hi,hm⟩ := point_origin parts p hp
  by_cases h0:m=0
  · subst m; contradiction
  by_cases h1:m=1
  · subst m
    have e : p = Point.fixed i := List.mem_singleton.mp hm
    subst p
    exact hp
  by_cases h2:m=2
  · subst m
    rw [partPoints_map] at hm
    obtain ⟨x,hx,rfl⟩ := List.mem_map.mp hm
    have ht : negativeTwo (pointAt 2 i x) = true := by rfl
    have ht' : pointAt 2 i x ∈ orderedTwos parts := List.mem_filter.mpr ⟨hp,ht⟩
    exact (List.mem_filter.mp (two_successor_index parts _ ht').1).1
  · have h3 : 3≤m := by omega
    obtain ⟨j,hj,rfl⟩ := partPoints_large_covered m i h3 p hm
    rw [successor_cycleAt,phaseNext_cycleAt m i j h3 hj]
    exact part_subset_points parts i m hi _ (cycleAt_mem m i _ h3 (Nat.mod_lt _ (by omega)))
#print axioms successor_closed
end Construct
