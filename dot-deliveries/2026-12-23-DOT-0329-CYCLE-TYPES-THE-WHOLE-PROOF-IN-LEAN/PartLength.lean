import Construct
namespace Construct
theorem partPoints_length (m id : Nat) : (partPoints m id).length = m := by
  unfold partPoints
  rw [List.length_map, List.length_range]
#print axioms partPoints_length
end Construct
