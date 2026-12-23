import IterMultiple
namespace Construct
theorem iter_mod_period (p:List Nat) (m k x:Nat) (h:iter p m x=x) :
    iter p k x=iter p (k % m) x := by
  calc
    iter p k x = iter p (k % m + m*(k/m)) x := congrArg (fun t=>iter p t x) (Nat.mod_add_div k m).symm
    _ = iter p (k % m) (iter p (m*(k/m)) x) := iter_add _ _ _ _
    _ = iter p (k % m) x := by rw [Nat.mul_comm m,iter_multiple p m (k/m) x h]
#print axioms iter_mod_period
end Construct
