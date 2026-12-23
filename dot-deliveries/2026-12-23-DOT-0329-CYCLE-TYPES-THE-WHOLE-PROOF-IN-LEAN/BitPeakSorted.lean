import SignedEnds
import SignedAsymm
namespace Construct

theorem bitPeak_sorted (bs:List Bool) : (bitPeak bs).Pairwise (SignedBefore bs) := by
  induction bs with
  | nil => exact List.Pairwise.nil
  | cons b bs ih =>
    have shift : ((bitPeak bs).map Nat.succ).Pairwise (SignedBefore (b::bs)) := by
      rw [List.pairwise_map]
      apply List.Pairwise.imp_of_mem (p:=ih)
      intro x y hx hy h
      exact (signed_before_shift b bs x y ((bitPeak_mem bs x).mp hx).1 ((bitPeak_mem bs y).mp hy).1).mpr h
    cases b with
    | true =>
      change ((bitPeak bs).map Nat.succ ++ [1]).Pairwise (SignedBefore (true::bs))
      rw [List.pairwise_append]
      refine ⟨shift,by simp,?_⟩
      intro x hx y hy
      obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hx
      have e:y=1 := List.mem_singleton.mp hy
      subst y
      exact signed_before_right bs z ((bitPeak_mem bs z).mp hz).1
    | false =>
      change (1::(bitPeak bs).map Nat.succ).Pairwise (SignedBefore (false::bs))
      rw [List.pairwise_cons]
      refine ⟨?_,shift⟩
      intro x hx
      obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hx
      exact signed_before_left bs z ((bitPeak_mem bs z).mp hz).1

theorem bitPeak_nodup (bs:List Bool) : (bitPeak bs).Nodup := by
  unfold List.Nodup
  apply (bitPeak_sorted bs).imp
  intro x y h e
  subst y
  exact signed_irrefl bs x h
#print axioms bitPeak_sorted
#print axioms bitPeak_nodup
end Construct
