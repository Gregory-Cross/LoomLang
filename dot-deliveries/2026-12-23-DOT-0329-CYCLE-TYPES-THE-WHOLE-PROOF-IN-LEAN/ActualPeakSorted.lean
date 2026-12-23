import PeakSorted
namespace Construct

theorem peak_signed_sorted (parts:List Nat) : (peakWord parts).Pairwise (SignedBefore (bits parts)) := by
  unfold peakWord
  rw [List.pairwise_map,List.pairwise_iff_getElem]
  intro i j hi hj hij
  apply ordered_successors parts _ _ (List.getElem_mem hi) (List.getElem_mem hj)
  rwa [rank_at_index parts i hi,rank_at_index parts j hj]
#print axioms peak_signed_sorted
end Construct
