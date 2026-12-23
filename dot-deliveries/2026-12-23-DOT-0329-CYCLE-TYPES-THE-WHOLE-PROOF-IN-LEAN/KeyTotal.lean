import KeyRel
namespace Construct

theorem key_total (a b : Point) :
    (compare (key a) (key b) != .gt) || (compare (key b) (key a) != .gt) := by
  simp only [notGreater_isLE, Bool.or_eq_true_iff]
  by_cases h : (compare (key a) (key b)).isLE
  · exact Or.inl h
  · have e := Std.OrientedCmp.lt_of_not_isLE (cmp := (compare : (Int × Int × Int × Int) → _ → _)) (a := key a) (b := key b) h
    exact Or.inr (by rw [e]; rfl)
#print axioms key_total
end Construct
