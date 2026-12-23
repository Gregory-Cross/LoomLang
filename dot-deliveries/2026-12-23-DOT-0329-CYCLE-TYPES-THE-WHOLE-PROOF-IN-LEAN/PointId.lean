import PointDefs
namespace Construct

theorem pointAt_id (m id i : Nat) : pointId (pointAt m id i) = id := by
  unfold pointAt
  by_cases h1 : m = 1
  · simp only [beq_iff_eq,if_pos h1,pointId]
  by_cases h2 : m = 2
  · simp only [beq_iff_eq,if_neg h1,if_pos h2,pointId]
  by_cases hi : i = 0
  · simp only [beq_iff_eq,if_neg h1,if_neg h2,if_pos hi,pointId]
  by_cases hj : i = 1
  · simp only [beq_iff_eq,if_neg h1,if_neg h2,if_neg hi,if_pos hj,pointId]
  · simp only [beq_iff_eq,if_neg h1,if_neg h2,if_neg hi,if_neg hj,pointId]

theorem partPoints_id (m id : Nat) (p : Point) (h : p ∈ partPoints m id) : pointId p = id := by
  rw [partPoints_map] at h
  obtain ⟨i,hi,rfl⟩ := List.mem_map.mp h
  exact pointAt_id m id i
#print axioms pointAt_id
#print axioms partPoints_id
end Construct
