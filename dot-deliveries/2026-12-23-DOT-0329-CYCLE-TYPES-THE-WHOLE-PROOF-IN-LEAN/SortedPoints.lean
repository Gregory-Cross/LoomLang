import KeyTotal
namespace Construct

theorem points_sorted (parts : List Nat) :
    (points parts).Pairwise (fun x y => compare (key x) (key y) != .gt) := by
  unfold points
  exact List.sorted_mergeSort key_trans key_total (allPoints parts 0)
#print axioms points_sorted
end Construct
