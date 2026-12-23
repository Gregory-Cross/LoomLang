import PointClass
import PointNodup
namespace Construct

theorem all_point_class (parts : List Nat) (base : Nat) (p : Point) (h : p ∈ allPoints parts base) :
    PositiveValid p ∨ NegativeLargeValid p ∨ TwoPoint p := by
  induction parts generalizing base with
  | nil => simp [allPoints] at h
  | cons a rest ih =>
    rw [allPoints,List.mem_append] at h
    exact h.elim (part_point_class a base p) (ih (base+1))

theorem actual_point_class (parts : List Nat) (p : Point) (h : p ∈ points parts) :
    PositiveValid p ∨ NegativeLargeValid p ∨ TwoPoint p :=
    all_point_class parts 0 p ((points_perm parts).mem_iff.mp h)

#print axioms all_point_class
#print axioms actual_point_class
end Construct
