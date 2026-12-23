import LabelsDomain
namespace Construct
theorem reflected_labels_perm (parts:List Nat) : ((points parts).map (reflectedLabel parts)).Perm (labels parts.sum) := by
  apply nodup_eq_len_subset_perm
  · unfold List.Nodup
    rw [List.pairwise_map]
    apply List.Pairwise.imp_of_mem (p:=points_nodup parts)
    intro p q hp hq ne he
    apply ne
    apply rank0_injective parts p q hp hq
    exact Nat.succ.inj (reflect_injective _ _ _ (rank_bounds parts p hp) (rank_bounds parts q hq) he)
  · exact labels_nodup _
  · unfold labels
    rw [List.length_map,List.length_map,points_length,List.length_range]
  · intro x hx
    obtain ⟨p,hp,rfl⟩ := List.mem_map.mp hx
    exact (label_mem _ _).mpr (reflect_closed _ _ (rank_bounds parts p hp))
#print axioms reflected_labels_perm
end Construct
