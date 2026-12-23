import BitPeak
namespace Construct

theorem bitPeak_mem (bs:List Bool) (x:Nat) : x∈bitPeak bs ↔ 1≤x ∧ x≤bs.length := by
  induction bs generalizing x with
  | nil => change x∈([]:List Nat) ↔ 1≤x ∧ x≤0; simp only [List.not_mem_nil,false_iff]; omega
  | cons b bs ih =>
    have piece : x∈(bitPeak bs).map Nat.succ ↔ 2≤x ∧ x≤bs.length+1 := by
      constructor
      · intro h
        obtain ⟨y,hy,rfl⟩ := List.mem_map.mp h
        have hb := (ih y).mp hy
        omega
      · intro h
        have hy : 1≤x-1 ∧ x-1≤bs.length := by omega
        exact List.mem_map.mpr ⟨x-1,(ih _).mpr hy,by omega⟩
    cases b with
    | true =>
      change x∈(bitPeak bs).map Nat.succ ++ [1] ↔ 1≤x ∧ x≤bs.length+1
      rw [List.mem_append,List.mem_singleton,piece]; omega
    | false =>
      change x∈1::(bitPeak bs).map Nat.succ ↔ 1≤x ∧ x≤bs.length+1
      rw [List.mem_cons,piece]; omega
#print axioms bitPeak_mem
end Construct
