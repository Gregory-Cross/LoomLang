import Construct
namespace Construct

theorem nodup_eq_len_subset_perm (xs ys:List Nat) (hx:xs.Nodup) (hy:ys.Nodup)
    (hl:xs.length=ys.length) (hs:∀ x∈xs,x∈ys) : xs.Perm ys := by
  induction xs generalizing ys with
  | nil =>
    have e : ys=[] := List.length_eq_zero_iff.mp hl.symm
    subst ys; exact List.Perm.nil
  | cons x xs ih =>
    have hm:x∈ys := hs x (List.mem_cons_self)
    have hn := List.nodup_cons.mp hx
    have hs':∀ z∈xs,z∈ys.erase x := by
      intro z hz
      exact (hy.mem_erase_iff).mpr ⟨(fun e => hn.1 (e ▸ hz)),hs z (List.mem_cons_of_mem _ hz)⟩
    have he : xs.length=(ys.erase x).length := by rw [List.length_erase_of_mem hm]; simp at hl; omega
    have pp := ih _ hn.2 (hy.erase _) he hs'
    exact (pp.cons x).trans (List.perm_cons_erase hm).symm
#print axioms nodup_eq_len_subset_perm
end Construct
