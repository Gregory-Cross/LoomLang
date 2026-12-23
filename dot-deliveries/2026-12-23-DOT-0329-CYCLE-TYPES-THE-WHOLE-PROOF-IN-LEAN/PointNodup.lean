import AllNodup
namespace Construct
theorem points_perm (parts : List Nat) : List.Perm (points parts) (allPoints parts 0) := by
  unfold points
  exact List.mergeSort_perm _ _

theorem points_nodup (parts : List Nat) : (points parts).Nodup :=
  (points_perm parts).symm.nodup (allPoints_nodup parts 0)

#print axioms points_perm
#print axioms points_nodup
end Construct
