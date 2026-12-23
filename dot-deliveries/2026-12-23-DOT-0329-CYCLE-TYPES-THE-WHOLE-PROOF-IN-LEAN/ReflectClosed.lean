import PermutationDomain
namespace Construct
theorem reflect_closed (n i:Nat) (h:InRange n i) : InRange n (reflect n i) := by
  change 1≤i ∧ i≤n at h
  change 1≤n+1-i ∧ n+1-i≤n
  omega

#print axioms reflect_closed
end Construct
