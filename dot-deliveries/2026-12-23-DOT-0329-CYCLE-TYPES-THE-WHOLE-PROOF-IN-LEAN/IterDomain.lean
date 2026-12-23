import ValueInjective
namespace Construct

theorem iter_closed (p:List Nat) (n k i:Nat) (hp:IsPermutation n p) (hi:InRange n i) : InRange n (iter p k i) := by
  induction k with
  | zero => exact hi
  | succ k ih => exact value_closed p n _ hp ih

theorem iter_inj (p:List Nat) (n k x y:Nat) (hp:IsPermutation n p) (hx:InRange n x) (hy:InRange n y)
    (e:iter p k x=iter p k y):x=y := by
  induction k with
  | zero => exact e
  | succ k ih =>
    apply ih
    exact value_inj p n _ _ hp (iter_closed p n k x hp hx) (iter_closed p n k y hp hy) e
#print axioms iter_closed
#print axioms iter_inj
end Construct
