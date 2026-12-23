import SignedOrder
namespace Construct
theorem signed_irrefl (bs:List Bool) (x:Nat) : ¬SignedBefore bs x x := by
  unfold SignedBefore
  split <;> rename_i h <;> simp_all

theorem signed_asymm (bs:List Bool) (x y:Nat) (h:SignedBefore bs x y) : ¬SignedBefore bs y x := by
  unfold SignedBefore at *
  cases hx:signAt bs x <;> cases hy:signAt bs y <;> simp_all <;> omega
#print axioms signed_irrefl
#print axioms signed_asymm
end Construct
