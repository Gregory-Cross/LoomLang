import PartNodup
import PointsIds
namespace Construct
theorem allPoints_nodup (parts : List Nat) (id : Nat) : (allPoints parts id).Nodup := by
  induction parts generalizing id with
  | nil => exact List.nodup_nil
  | cons m ms ih =>
    change (partPoints m id ++ allPoints ms (id+1)).Nodup
    unfold List.Nodup
    apply List.pairwise_append.mpr
    refine ⟨partPoints_nodup m id, ih (id+1), ?_⟩
    intro p hp q hq he
    have h1 := partPoints_id m id p hp
    have h2 := allPoints_id_le ms (id+1) q hq
    rw [← he, h1] at h2
    exact Nat.not_succ_le_self _ h2


#print axioms allPoints_nodup
end Construct
