import IterAdd
namespace Construct
theorem iter_eq_after_one (p : List Nat) (k x y : Nat) (hk:0<k) (h:value p x=value p y) :
    iter p k x=iter p k y := by
  cases k with
  | zero => contradiction
  | succ a =>
    change iter p (a+1) x=iter p (a+1) y
    rw [iter_add,iter_add]
    exact congrArg (iter p a) h


#print axioms iter_eq_after_one
end Construct
