import KeyLex
namespace Construct

theorem phase_order_AB (m i n j : Nat) :
    compare (key (phaseNext (.b n j))) (key (phaseNext (.a m i))) = .lt := by
  simp [phaseNext,key,tuple4_compare_lt]
#print axioms phase_order_AB
end Construct
