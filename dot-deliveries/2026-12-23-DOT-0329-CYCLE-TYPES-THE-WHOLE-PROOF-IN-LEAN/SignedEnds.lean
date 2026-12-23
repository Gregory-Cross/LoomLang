import SignedShift
namespace Construct
theorem signed_before_left (bs:List Bool) (x:Nat) (hx:1≤x) : SignedBefore (false::bs) 1 (x+1) := by
  unfold SignedBefore
  rw [sign_at_one]
  exact Or.inr (by omega)

theorem signed_before_right (bs:List Bool) (x:Nat) (hx:1≤x) : SignedBefore (true::bs) (x+1) 1 := by
  unfold SignedBefore
  rw [sign_at_one]
  split
  · exact ⟨rfl,by omega⟩
  · exact Or.inl rfl

#print axioms signed_before_left
#print axioms signed_before_right
end Construct
