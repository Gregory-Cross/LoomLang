import KeyLex
namespace Construct

theorem phase_order_AA (m i n j : Nat)
    (h : compare (key (.a m i)) (key (.a n j)) = .lt) :
    compare (key (phaseNext (.a n j))) (key (phaseNext (.a m i))) = .lt := by
  simp [phaseNext,key,tuple4_compare_lt] at h ⊢
  omega
#print axioms phase_order_AA
end Construct
