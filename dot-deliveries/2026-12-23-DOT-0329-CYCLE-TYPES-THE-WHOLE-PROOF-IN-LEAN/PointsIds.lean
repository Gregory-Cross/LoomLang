import PointId
namespace Construct
theorem allPoints_id_le (parts : List Nat) (id : Nat) (p : Point)
    (h : p ∈ allPoints parts id) : id ≤ pointId p := by
  induction parts generalizing id with
  | nil => contradiction
  | cons m ms ih =>
    change p ∈ partPoints m id ++ allPoints ms (id+1) at h
    rcases List.mem_append.mp h with h | h
    · rw [partPoints_id m id p h]; exact Nat.le_refl _
    · exact Nat.le_trans (Nat.le_succ id) (ih (id+1) h)


#print axioms allPoints_id_le
end Construct
