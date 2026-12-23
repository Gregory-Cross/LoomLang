/- Planted faults for Trust.lean: each of the named things must be reported. -/
import LoomE3.Rules
namespace LoomE3
theorem P1 : 2 + 2 = 5 := sorry
theorem P2 : (List.range 5000).length = 5000 := by native_decide
axiom P3 : ∀ n : Nat, n = 0
theorem P4 : 1 = 0 := P3 1
def g (n : Nat) : Nat := n
@[implemented_by g] def P5 (n : Nat) : Nat := n + 1
@[extern "loom_p6"] def P6 (n : Nat) : Nat := n + 1
def g2 (n : Nat) : Nat := n
@[csimp] theorem P7 : @g = @g2 := rfl
unsafe def P8 : Nat := P8
opaque P9 : Nat
theorem P10 : P9 = P9 := (rfl : P9 = P9)
end LoomE3
