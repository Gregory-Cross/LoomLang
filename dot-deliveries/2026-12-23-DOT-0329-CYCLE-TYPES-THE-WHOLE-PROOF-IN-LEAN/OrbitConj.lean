import OrbitDefs
namespace SignedOrder
theorem iterate_conjugate {α β : Type} (f : α → α) (g : β → β) (label : α → β)
    (conj : ∀ x, g (label x) = label (f x)) (k : Nat) (x : α) :
    iterate g k (label x) = label (iterate f k x) := by
  induction k with
  | zero => rfl
  | succ k ih =>
    change g (iterate g k (label x)) = label (f (iterate f k x))
    rw [ih, conj]

theorem period_conjugate {α β : Type} (f : α → α) (g : β → β) (label : α → β)
    (inj : ∀ x y, label x = label y → x = y)
    (conj : ∀ x, g (label x) = label (f x)) (k : Nat) (x : α) :
    iterate g k (label x) = label x ↔ iterate f k x = x := by
  rw [iterate_conjugate f g label conj k x]
  exact ⟨fun h => inj _ _ h, congrArg label⟩

#print axioms iterate_conjugate
#print axioms period_conjugate
end SignedOrder
