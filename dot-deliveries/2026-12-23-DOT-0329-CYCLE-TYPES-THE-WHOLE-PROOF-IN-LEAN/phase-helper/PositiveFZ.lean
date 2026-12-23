import KeyLex
namespace Construct

theorem phase_order_fixed_zero (i m j r : Nat) :
    compare (key (phaseNext (.fixed i))) (key (phaseNext (.zero m j r))) = .lt := by
  by_cases er : r=1 <;> simp [phaseNext,er,key,tuple4_compare_lt]
#print axioms phase_order_fixed_zero
end Construct
