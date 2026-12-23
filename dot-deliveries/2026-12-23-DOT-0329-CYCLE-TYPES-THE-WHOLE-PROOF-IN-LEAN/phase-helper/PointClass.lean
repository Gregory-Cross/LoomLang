import PositiveOrder
import PointDefs
namespace Construct

def TwoPoint (p : Point) : Prop := ∃ id side, p = .two id side

theorem part_point_class (m id : Nat) (p : Point) (h : p ∈ partPoints m id) :
    PositiveValid p ∨ NegativeLargeValid p ∨ TwoPoint p := by
  rw [partPoints_map] at h
  obtain ⟨i,hi,rfl⟩ := List.mem_map.mp h
  have hi' := List.mem_range.mp hi
  by_cases hm1 : m=1
  · exact Or.inl (by simp [pointAt,hm1,PositiveValid])
  by_cases hm2 : m=2
  · exact Or.inr (Or.inr (by simp [pointAt,hm2,TwoPoint]))
  have hm : 3≤m := by omega
  by_cases hi0 : i=0
  · exact Or.inr (Or.inl (by simp [pointAt,hm1,hm2,hi0,NegativeLargeValid,hm]))
  by_cases hi1 : i=1
  · exact Or.inr (Or.inl (by simp [pointAt,hm1,hm2,hi0,hi1,NegativeLargeValid,hm]))
  exact Or.inl (by simp [pointAt,hm1,hm2,hi0,hi1,PositiveValid]; omega)

#print axioms part_point_class
end Construct
