import PointId
namespace Construct

theorem pointAt_index (m id i : Nat) (h : i < m) : pointIndex (pointAt m id i) = i := by
  unfold pointAt
  by_cases h1 : m = 1
  · have hi : i = 0 := by omega
    subst m; subst i; rfl
  by_cases h2 : m = 2
  · have hi : i = 0 ∨ i = 1 := by omega
    subst m
    rcases hi with rfl | rfl <;> rfl
  simp only [beq_iff_eq,if_neg h1,if_neg h2]
  by_cases hi0 : i = 0
  · subst i; rfl
  by_cases hi1 : i = 1
  · subst i; rfl
  simp only [if_neg hi0,if_neg hi1,pointIndex]
  omega

theorem pointAt_injectiveInPart (m id i j : Nat) (hi : i < m) (hj : j < m)
    (h : pointAt m id i = pointAt m id j) : i = j := by
  have he := congrArg pointIndex h
  rw [pointAt_index m id i hi, pointAt_index m id j hj] at he
  exact he
#print axioms pointAt_index
#print axioms pointAt_injectiveInPart
end Construct
