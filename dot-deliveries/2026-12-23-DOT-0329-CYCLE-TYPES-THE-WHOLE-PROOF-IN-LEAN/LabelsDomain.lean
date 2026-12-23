import PointLabelList
namespace Construct
theorem labels_nodup (n:Nat) : (labels n).Nodup := by
  unfold labels List.Nodup
  rw [List.pairwise_map]
  apply (List.nodup_range (n:=n)).imp
  intro x y h he
  exact h (Nat.succ.inj he)

theorem label_mem (n x:Nat) : x∈labels n ↔ InRange n x := by
  unfold labels InRange
  constructor
  · intro hx
    obtain ⟨j,hj,rfl⟩ := List.mem_map.mp hx
    have h:=List.mem_range.mp hj
    omega
  · intro h
    exact List.mem_map.mpr ⟨x-1,List.mem_range.mpr (by omega),by omega⟩

#print axioms labels_nodup
#print axioms label_mem
end Construct
