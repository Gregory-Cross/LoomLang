import RepsDef
namespace Construct
theorem periodLabels_nodup (n:Nat) (p:List Nat) (m:Nat) : (periodLabels n p m).Nodup := by
  exact (labels_nodup n).filter _
theorem periodReps_nodup (n:Nat) (p:List Nat) (m:Nat) : (periodReps n p m).Nodup := by
  exact ((labels_nodup n).filter _).filter _
#print axioms periodLabels_nodup
#print axioms periodReps_nodup
end Construct
