import PositiveOrder
import PointOrigin
import PeakTwoBase
namespace Construct

def ValidPoint (p : Point) : Prop := PositiveValid p ∨ NegativeLargeValid p ∨ negativeTwo p=true

theorem pointAt_valid (m id i : Nat) (h:i<m) : ValidPoint (pointAt m id i) := by
  unfold pointAt
  by_cases h1:m=1
  · subst m; exact Or.inl True.intro
  by_cases h2:m=2
  · subst m; exact Or.inr (Or.inr rfl)
  have hm : 3≤m := by omega
  simp only [beq_iff_eq,if_neg h1,if_neg h2]
  by_cases i0:i=0
  · subst i
    exact Or.inr (Or.inl hm)
  by_cases i1:i=1
  · subst i
    exact Or.inr (Or.inl hm)
  rw [if_neg i0,if_neg i1]
  apply Or.inl
  exact ⟨hm,by omega,by omega⟩

theorem points_valid (parts : List Nat) (p : Point) (hp:p∈points parts) : ValidPoint p := by
  obtain ⟨i,m,h,hm⟩ := point_origin parts p hp
  rw [partPoints_map] at hm
  obtain ⟨j,hj,rfl⟩ := List.mem_map.mp hm
  exact pointAt_valid m i j (List.mem_range.mp hj)
#print axioms pointAt_valid
#print axioms points_valid
end Construct
