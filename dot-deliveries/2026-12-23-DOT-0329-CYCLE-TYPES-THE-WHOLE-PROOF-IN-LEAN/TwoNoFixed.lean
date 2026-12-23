import TwoDef
import Std
namespace SignedOrder

theorem revPair_noFixed (k j : Nat) (h : j < 2*k) : revPair k j ≠ j := by
  unfold revPair
  omega
#print axioms revPair_noFixed
end SignedOrder
