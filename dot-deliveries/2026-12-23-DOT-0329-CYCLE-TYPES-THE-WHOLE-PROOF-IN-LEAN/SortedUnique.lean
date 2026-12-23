import Construct
namespace Construct

theorem sorted_perm_unique (R:Nat→Nat→Prop) (asym:∀ x y,R x y→¬R y x)
    (xs ys:List Nat) (hx:xs.Pairwise R) (hy:ys.Pairwise R) (hp:xs.Perm ys) : xs=ys := by
  induction xs generalizing ys with
  | nil => have e : ys=[] := List.length_eq_zero_iff.mp hp.length_eq.symm; exact e.symm
  | cons x xs ih =>
    cases ys with
    | nil => exact False.elim (List.not_perm_cons_nil hp)
    | cons y ys =>
      have hx' := List.pairwise_cons.mp hx
      have hy' := List.pairwise_cons.mp hy
      have e:x=y := by
        by_cases ne:x=y
        · exact ne
        · exfalso
          have xm : x∈y::ys := hp.mem_iff.mp List.mem_cons_self
          have ym : y∈x::xs := hp.mem_iff.mpr List.mem_cons_self
          have xm' := (List.mem_cons.mp xm).resolve_left ne
          have ym' := (List.mem_cons.mp ym).resolve_left (Ne.symm ne)
          exact asym x y (hx'.1 _ ym') (hy'.1 _ xm')
      subst y
      rw [ih _ hx'.2 hy'.2 (hp.cons_inv)]
#print axioms sorted_perm_unique
end Construct
