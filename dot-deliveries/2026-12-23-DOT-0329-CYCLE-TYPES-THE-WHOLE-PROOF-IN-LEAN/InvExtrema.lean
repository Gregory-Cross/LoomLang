import InvSnoc
namespace Construct

theorem inv_snoc_min (xs : List Nat) (x : Nat) (h : ∀ y ∈ xs, x < y) :
    inversionNumber (xs ++ [x]) = inversionNumber xs + xs.length := by
  rw [inv_snoc]
  have hf : xs.filter (fun y => decide (x < y)) = xs := List.filter_eq_self.mpr (by
    intro y hy
    exact decide_eq_true (h y hy))
  rw [hf]

theorem inv_snoc_max (xs : List Nat) (x : Nat) (h : ∀ y ∈ xs, y < x) :
    inversionNumber (xs ++ [x]) = inversionNumber xs := by
  rw [inv_snoc]
  have hf : xs.filter (fun y => decide (x < y)) = [] := List.filter_eq_nil_iff.mpr (by
    intro y hy ht
    exact Nat.not_lt_of_ge (Nat.le_of_lt (h y hy)) (of_decide_eq_true ht))
  rw [hf]; rfl
#print axioms inv_snoc_min
#print axioms inv_snoc_max
end Construct
