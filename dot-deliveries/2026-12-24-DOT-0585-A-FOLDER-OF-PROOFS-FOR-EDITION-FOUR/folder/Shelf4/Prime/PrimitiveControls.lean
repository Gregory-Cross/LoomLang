import Shelf4.Prim
namespace LoomE4
def observe (o:PrimOp) (x y:Value) : Value×Nat×Nat :=
  let r:=primEvent o x y
  (r.2,r.1.work,r.1.cons)
-- Independently hand-derived operation-only values and exact paired prices.
example : observe .mul (.nat 0) (.nat 13) = (.nat 0,61,1) := rfl
example : observe .mul (.nat 1) (.nat 13) = (.nat 13,61,4) := rfl
example : observe .mul (.nat 2) (.nat 3) = (.nat 6,56,3) := rfl
example : observe .divmod (.nat 13) (.nat 0) = (.tuple [.nat 0,.nat 13],9,3) := rfl
example : observe .divmod (.nat 0) (.nat 8) = (.tuple [.nat 0,.nat 0],47,5) := rfl
example : observe .divmod (.nat 7) (.nat 1) = (.tuple [.nat 7,.nat 0],67,7) := rfl
example : observe .divmod (.nat 5) (.nat 6) = (.tuple [.nat 0,.nat 5],77,7) := rfl
example : observe .divmod (.nat 7) (.nat 3) = (.tuple [.nat 2,.nat 1],69,6) := rfl
example : observe .shl (.nat 0) (.nat (2^64)) = (.nat 0,80,1) := by
  unfold observe primEvent
  simp only [Nat.zero_shiftLeft]
  rfl
example : observe .shl (.nat 1) (.nat 4) = (.nat 16,43,5) := rfl
example : observe .shr (.nat 13) (.nat 16) = (.nat 0,27,1) := rfl
example : observe .shr (.nat 0) (.nat 1) = (.nat 0,17,1) := rfl
example : observe .band (.nat 0) (.nat 1) = (.nat 0,21,1) := rfl
example : observe .band (.nat 8) (.nat 3) = (.nat 0,31,1) := rfl
example : observe .bor (.nat 1) (.nat 8) = (.nat 9,30,4) := rfl
example : observe .bxor (.nat 13) (.nat 8) = (.nat 5,37,3) := rfl
example : observe .divmod (.tuple []) (.nat 0) = (Value.none,3,0) := rfl
-- Fault control: zero divisor must return pair not none.
example : (primEvent .divmod (.nat 13) (.nat 0)).2 ≠ Value.none := by rw [divmod_zero]; simp [Value.none]
end LoomE4
