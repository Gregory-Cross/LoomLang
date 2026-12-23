import OrbitDefs
namespace SignedOrder
theorem iterate_commute {α : Type} (f g : α → α)
    (comm : ∀ x, f (g x) = g (f x)) (k : Nat) (x : α) :
    iterate f k (g x) = g (iterate f k x) := by
  induction k with
  | zero => rfl
  | succ k ih =>
    change f (iterate f k (g x)) = g (f (iterate f k x))
    rw [ih, comm]

theorem iterate_inverse {α : Type} (f g : α → α)
    (fg : ∀ x, f (g x) = x) (gf : ∀ x, g (f x) = x) (k : Nat) (x : α) :
    iterate f k (iterate g k x) = x := by
  induction k with
  | zero => rfl
  | succ k ih =>
    have comm : ∀ y, f (g y) = g (f y) := fun y => (fg y).trans (gf y).symm
    change f (iterate f k (g (iterate g k x))) = x
    rw [iterate_commute f g comm k (iterate g k x), fg, ih]

theorem period_inverse {α : Type} (f g : α → α)
    (fg : ∀ x, f (g x) = x) (gf : ∀ x, g (f x) = x) (k : Nat) (x : α) :
    iterate f k x = x ↔ iterate g k x = x := by
  constructor
  · intro h
    have e := iterate_inverse g f gf fg k x
    rw [h] at e
    exact e
  · intro h
    have e := iterate_inverse f g fg gf k x
    rw [h] at e
    exact e
#print axioms iterate_commute
#print axioms iterate_inverse
#print axioms period_inverse
end SignedOrder
