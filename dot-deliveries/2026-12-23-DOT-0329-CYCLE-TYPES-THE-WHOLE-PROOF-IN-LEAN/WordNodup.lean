import WordRange
namespace Construct

theorem interval_nodup (bs : List Bool) : (intervalWord bs).Nodup := by
  induction bs with
  | nil => exact List.nodup_nil
  | cons b bs ih =>
    cases b with
    | false =>
      change (intervalWord bs ++ [(intervalWord bs).length+1]).Nodup
      unfold List.Nodup
      apply List.pairwise_append.mpr
      refine ⟨ih, List.pairwise_singleton _ _, ?_⟩
      intro a ha y hy
      have e : y = (intervalWord bs).length+1 := List.mem_singleton.mp hy
      subst y
      exact Nat.ne_of_lt (Nat.lt_succ_of_le (interval_range bs a ha).2)
    | true =>
      change ((intervalWord bs).map Nat.succ ++ [1]).Nodup
      unfold List.Nodup
      apply List.pairwise_append.mpr
      refine ⟨?_, List.pairwise_singleton _ _, ?_⟩
      · exact List.Pairwise.map Nat.succ (fun _ _ h e => h (Nat.succ.inj e)) ih
      · intro a ha y hy
        have e : y = 1 := List.mem_singleton.mp hy
        subst y
        obtain ⟨z,hz,rfl⟩ := List.mem_map.mp ha
        exact Nat.ne_of_gt (Nat.lt_succ_of_le (interval_range bs z hz).1)
#print axioms interval_nodup
end Construct
