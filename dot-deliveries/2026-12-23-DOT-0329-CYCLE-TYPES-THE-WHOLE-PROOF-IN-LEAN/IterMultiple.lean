import IterAdd
namespace Construct
theorem iter_multiple (p : List Nat) (m k x : Nat) (h : iter p m x=x) : iter p (k*m) x=x := by
  induction k with
  | zero => rw [Nat.zero_mul]; rfl
  | succ k ih =>
    rw [Nat.succ_mul,iter_add,h,ih]


#print axioms iter_multiple
end Construct
