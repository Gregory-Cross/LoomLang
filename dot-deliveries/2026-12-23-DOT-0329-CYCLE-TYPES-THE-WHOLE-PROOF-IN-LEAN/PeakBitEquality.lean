import ActualPeakSorted
import BitPeakSorted
import SortedUnique
import FiniteSubset
import BitConj
import PeakPermutation
namespace Construct

theorem peak_bit_equal (parts:List Nat) : peakWord parts=bitPeak (bits parts) := by
  have hlen:(bits parts).length=parts.sum := by unfold bits; rw [List.length_map,points_length]
  have pp:=peak_permutation parts
  apply sorted_perm_unique _ (signed_asymm (bits parts)) _ _ (peak_signed_sorted parts) (bitPeak_sorted (bits parts))
  apply nodup_eq_len_subset_perm _ _ pp.2.1 (bitPeak_nodup _)
  · rw [pp.1,bitPeak_length,hlen]
  · intro x hx
    have hb:=pp.2.2 x hx
    apply (bitPeak_mem _ _).mpr
    rwa [hlen]

theorem witness_peak_conjugate (parts:List Nat) : BitConjugate (witness parts) (peakWord parts) := by
  unfold witness
  rw [peak_bit_equal]
  exact bit_conjugate (bits parts)
#print axioms peak_bit_equal
#print axioms witness_peak_conjugate
end Construct
