import Shelf.TrialWhole
import Shelf.Pell.Converse
open LoomE3 Shelf10 Pell Pell501
-- the old final statements, word for word, from the new theorems
theorem A (d a0 x y : Nat) (rs : List Pell501.Row) (actualPrice : Pair)
    (observed : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice) :
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧ ∀ X Y : Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X := by
  obtain ⟨o, ho, _, h, _⟩ := observed actualPrice
  exact Trial.smallest d a0 x y rs ho (h ⟨Nat.le_refl _, Nat.le_refl _⟩).1
example : type_of% @A = type_of% @PellWhole511.smallest := rfl
example : type_of% @Trial.acceptsLeast = type_of% @PellWhole516.acceptsLeast := rfl
#print axioms A
#print axioms Trial.acceptsLeast
