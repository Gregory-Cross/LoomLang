import NodupCounting
namespace Construct

theorem uniform_blocks_length (reps:List Nat) (orbit:Nat→List Nat) (m:Nat)
    (hl:∀ x∈reps,(orbit x).length=m) : (reps.flatMap orbit).length=m*reps.length := by
  induction reps with
  | nil => simp
  | cons x xs ih =>
    change (orbit x ++ xs.flatMap orbit).length=m*(xs.length+1)
    rw [List.length_append,hl x List.mem_cons_self,ih (fun z hz => hl z (List.mem_cons_of_mem _ hz)),Nat.mul_add,Nat.mul_one,Nat.add_comm]

theorem disjoint_blocks_count (reps xs:List Nat) (orbit:Nat→List Nat) (m:Nat)
    (hn:xs.Nodup)
    (hl:∀ x∈reps,(orbit x).length=m)
    (ho:∀ x∈reps,(orbit x).Nodup)
    (hd:reps.Pairwise (fun a b => ∀ x∈orbit a,∀ y∈orbit b,x≠y))
    (hc:∀ x,x∈xs↔x∈reps.flatMap orbit) : xs.length=m*reps.length := by
  have hf : (reps.flatMap orbit).Nodup := List.pairwise_flatMap.mpr ⟨ho,hd⟩
  rw [(nodup_mem_perm xs _ hn hf hc).length_eq, uniform_blocks_length reps orbit m hl]
#print axioms uniform_blocks_length
#print axioms disjoint_blocks_count
end Construct
