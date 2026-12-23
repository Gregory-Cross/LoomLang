import WordNodup
import WordLength
import LengthCore
namespace Construct

theorem interval_permutation (bs : List Bool) : IsPermutation bs.length (intervalWord bs) := by
  unfold IsPermutation
  refine ⟨intervalWord_length bs, interval_nodup bs, ?_⟩
  intro i hi
  have h := interval_range bs i hi
  rw [intervalWord_length] at h
  exact h

theorem witness_length (parts : List Nat) : (witness parts).length = parts.sum := by
  unfold witness
  rw [intervalWord_length,bits_length]

theorem witness_permutation (parts : List Nat) : IsPermutation parts.sum (witness parts) := by
  unfold witness
  rw [← bits_length parts]
  exact interval_permutation (bits parts)
#print axioms interval_permutation
#print axioms witness_length
#print axioms witness_permutation
end Construct
