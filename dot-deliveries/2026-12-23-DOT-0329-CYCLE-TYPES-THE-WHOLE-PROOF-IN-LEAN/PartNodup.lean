import PointIndex
namespace Construct
theorem partPoints_nodup (m id : Nat) : (partPoints m id).Nodup := by
  rw [partPoints_map]
  unfold List.Nodup
  rw [List.pairwise_map]
  apply List.Pairwise.imp_of_mem (p := List.nodup_range)
  intro a b ha hb hab he
  exact hab (pointAt_injectiveInPart m id a b (List.mem_range.mp ha) (List.mem_range.mp hb) he)


#print axioms partPoints_nodup
end Construct
