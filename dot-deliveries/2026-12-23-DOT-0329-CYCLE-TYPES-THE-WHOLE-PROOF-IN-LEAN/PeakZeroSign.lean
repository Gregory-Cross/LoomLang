import PeakSignBase
namespace Construct

theorem zero_sign_correct (parts:List Nat) (m i r:Nat) (hv:3≤m ∧ 1≤r ∧ r≤m-2) :
    predecessorNegative (successor parts (.zero m i r))=sourceNegative (.zero m i r) := by
  unfold successor phaseNext sourceNegative
  by_cases h1:r=1
  · simp only [beq_iff_eq,if_pos h1,predecessorNegative,if_true]
  · simp only [beq_iff_eq,if_neg h1,predecessorNegative]
    have he : r-1 ≠ m-2 := by omega
    exact beq_eq_false_iff_ne.mpr he
#print axioms zero_sign_correct
end Construct
