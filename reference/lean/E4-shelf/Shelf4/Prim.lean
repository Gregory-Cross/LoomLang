import Shelf4.Reading
/-
What the operations that are new in edition 4 return on naturals.
-/
namespace LoomE4
theorem and_nat (x y:Nat) : (primEvent .band (.nat x) (.nat y)).2 = .nat (x &&& y) := rfl
theorem or_nat (x y:Nat) : (primEvent .bor (.nat x) (.nat y)).2 = .nat (x ||| y) := rfl
theorem xor_nat (x y:Nat) : (primEvent .bxor (.nat x) (.nat y)).2 = .nat (x ^^^ y) := rfl
theorem shl_nat (x y:Nat) : (primEvent .shl (.nat x) (.nat y)).2 = .nat (x <<< y) := rfl
theorem shr_nat (x y:Nat) : (primEvent .shr (.nat x) (.nat y)).2 = .nat (x >>> y) := rfl
theorem mul_nat (x y:Nat) : (primEvent .mul (.nat x) (.nat y)).2 = .nat (x*y) := rfl
theorem divmod_nat (x y:Nat) : (primEvent .divmod (.nat x) (.nat y)).2 = .tuple [.nat (x/y),.nat (x%y)] := rfl
theorem divmod_zero (x:Nat) : (primEvent .divmod (.nat x) (.nat 0)).2 = .tuple [.nat 0,.nat x] := by simp [divmod_nat]
end LoomE4
