import Shelf4.Reading
namespace LoomE4
-- This is an authored compatibility import, not the unavailable original Shelf4.Prim.
theorem mul_nat (x y:Nat) : (primEvent .mul (.nat x) (.nat y)).2 = .nat (x*y) := rfl
theorem and_nat (x y:Nat) : (primEvent .band (.nat x) (.nat y)).2 = .nat (x&&&y) := rfl
theorem or_nat (x y:Nat) : (primEvent .bor (.nat x) (.nat y)).2 = .nat (x|||y) := rfl
theorem xor_nat (x y:Nat) : (primEvent .bxor (.nat x) (.nat y)).2 = .nat (x^^^y) := rfl
theorem shl_nat (x y:Nat) : (primEvent .shl (.nat x) (.nat y)).2 = .nat (x<<<y) := rfl
theorem shr_nat (x y:Nat) : (primEvent .shr (.nat x) (.nat y)).2 = .nat (x>>>y) := rfl
end LoomE4
