import SignedOrder
namespace Construct
theorem sign_at_one (b:Bool) (bs:List Bool) : signAt (b::bs) 1=b := rfl

theorem sign_at_shift (b:Bool) (bs:List Bool) (x:Nat) (h:1≤x) : signAt (b::bs) (x+1)=signAt bs x := by
  unfold signAt
  rw [Nat.add_sub_cancel]
  cases x with
  | zero => omega
  | succ x => rfl

theorem signed_before_shift (b:Bool) (bs:List Bool) (x y:Nat) (hx:1≤x) (hy:1≤y) :
    SignedBefore (b::bs) (x+1) (y+1) ↔ SignedBefore bs x y := by
  unfold SignedBefore
  rw [sign_at_shift b bs x hx,sign_at_shift b bs y hy]
  split <;> simp only [Nat.add_lt_add_iff_right]

#print axioms sign_at_shift
#print axioms signed_before_shift
end Construct
