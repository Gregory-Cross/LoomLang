import RepsDef
namespace Construct
theorem periodReps_mem (n:Nat) (p:List Nat) (m x:Nat) :
    x∈periodReps n p m ↔ InRange n x ∧ cycleLen p x=m ∧ isCycleRep p x=true := by
  unfold periodReps
  rw [List.mem_filter,List.mem_filter,label_mem,beq_iff_eq]
  constructor
  · rintro ⟨⟨a,b⟩,c⟩; exact ⟨a,c,b⟩
  · rintro ⟨a,b,c⟩; exact ⟨⟨a,c⟩,b⟩
#print axioms periodReps_mem
end Construct
