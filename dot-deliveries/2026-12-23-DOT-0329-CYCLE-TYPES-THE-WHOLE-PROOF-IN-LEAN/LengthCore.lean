import PartLength
namespace Construct
theorem allPoints_length (parts : List Nat) (id : Nat) :
    (allPoints parts id).length = parts.sum := by
  induction parts generalizing id with
  | nil => rfl
  | cons m ms ih =>
    change (partPoints m id ++ allPoints ms (id+1)).length = m+ms.sum
    rw [List.length_append, partPoints_length, ih]
theorem points_length (parts : List Nat) : (points parts).length = parts.sum := by
  unfold points
  rw [List.length_mergeSort, allPoints_length]
theorem bits_length (parts : List Nat) : (bits parts).length = parts.sum := by
  unfold bits
  rw [List.length_map, points_length]
#print axioms allPoints_length
#print axioms points_length
#print axioms bits_length
end Construct
