import PointOrigin
import PeakActualPart
import PeakTwoActual
namespace Construct

theorem peak_every_point_returns (parts : List Nat) (p : Point) (hp:p∈points parts) :
    ∃ k>0, iter (peakWord parts) k (pointRank parts p) = pointRank parts p := by
  obtain ⟨i,m,hi,hm⟩ := point_origin parts p hp
  by_cases h0:m=0
  · subst m; contradiction
  by_cases h1:m=1
  · subst m
    have e : p = Point.fixed i := List.mem_singleton.mp hm
    subst p
    exact ⟨1,Nat.one_pos,peak_actual_fixed parts i hi⟩
  by_cases h2:m=2
  · subst m
    rw [partPoints_map] at hm
    obtain ⟨x,hx,rfl⟩ := List.mem_map.mp hm
    have ht : negativeTwo (pointAt 2 i x) = true := by rfl
    have ht' : pointAt 2 i x ∈ orderedTwos parts := List.mem_filter.mpr ⟨hp,ht⟩
    exact ⟨2,by decide,(peak_actual_two parts _ ht').1⟩
  · have h3 : 3≤m := by omega
    obtain ⟨j,hj,rfl⟩ := partPoints_large_covered m i h3 p hm
    exact ⟨m,by omega,(peak_actual_large parts i m j hi h3 hj).1⟩
#print axioms peak_every_point_returns
end Construct
