import Construct
namespace Construct

theorem notGreater_isLE (o : Ordering) : (o != .gt) = o.isLE := by cases o <;> rfl

theorem key_trans (a b c : Point) :
    (compare (key a) (key b) != .gt) → (compare (key b) (key c) != .gt) →
    (compare (key a) (key c) != .gt) := by
  simp only [notGreater_isLE]
  exact Std.TransOrd.isLE_trans (α := Int × Int × Int × Int)
#print axioms notGreater_isLE
#print axioms key_trans
end Construct
