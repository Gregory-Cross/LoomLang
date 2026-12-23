import Construct
namespace Construct

theorem nodup_count_indicator (xs:List Nat) (m:Nat) (hn:xs.Nodup) : xs.count m=if m∈xs then 1 else 0 := by
  induction xs with
  | nil => simp
  | cons a as ih =>
    have hh := List.nodup_cons.mp hn
    by_cases e:a=m
    · subst a
      rw [List.count_cons_self,List.count_eq_zero_of_not_mem hh.1]
      simp
    · rw [List.count_cons_of_ne e,ih hh.2]
      have ne:m≠a := Ne.symm e
      simp [ne]

theorem nodup_mem_perm (xs ys:List Nat) (hx:xs.Nodup) (hy:ys.Nodup)
    (mem:∀ x,x∈xs↔x∈ys) : xs.Perm ys := by
  apply List.perm_iff_count.mpr
  intro x
  rw [nodup_count_indicator xs x hx,nodup_count_indicator ys x hy]
  by_cases h:x∈xs
  · rw [if_pos h,if_pos ((mem x).mp h)]
  · rw [if_neg h,if_neg (fun k=>h ((mem x).mpr k))]
#print axioms nodup_count_indicator
#print axioms nodup_mem_perm
end Construct
