import WordPermutation
import WordStat
namespace Construct

-- Exactly the two universal parts of Target established so far. No cycle-type claim.
theorem witness_core (n : Nat) (parts : List Nat) (hp : IsPartition n parts) :
    IsPermutation n (witness parts) ∧ inversionNumber (witness parts) = majorIndex (witness parts) := by
  refine ⟨?_, witness_equal parts⟩
  have h := witness_permutation parts
  rw [hp.2] at h
  exact h

#print axioms witness_core
end Construct
