import RepsDef
namespace Construct
theorem periodLabels_mem (n:Nat) (p:List Nat) (m x:Nat) :
    x∈periodLabels n p m ↔ InRange n x ∧ cycleLen p x=m := by
  unfold periodLabels
  rw [List.mem_filter,label_mem,beq_iff_eq]
#print axioms periodLabels_mem
end Construct
