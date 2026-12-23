import InflatedParts
namespace Construct

theorem inflated_count (parts:List Nat) (m:Nat) : (inflated parts).count m=m*parts.count m := by
  induction parts with
  | nil => simp [inflated]
  | cons a as ih =>
    change (List.replicate a a ++ inflated as).count m=m*(a::as).count m
    rw [List.count_append,List.count_replicate,ih,List.count_cons]
    by_cases e:a=m
    · subst a; simp [Nat.mul_add,Nat.add_comm]
    · have ne:(a==m)=false := beq_eq_false_iff_ne.mpr e
      simp [ne]
#print axioms inflated_count
end Construct
