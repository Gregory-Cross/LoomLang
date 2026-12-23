import Construct
namespace Construct
theorem iter_add (p : List Nat) (a b x : Nat) : iter p (a+b) x = iter p a (iter p b x) := by
  induction a with
  | zero => rw [Nat.zero_add]; rfl
  | succ a ih =>
    rw [Nat.succ_add]
    change value p (iter p (a+b) x) = value p (iter p a (iter p b x))
    rw [ih]


#print axioms iter_add
end Construct
