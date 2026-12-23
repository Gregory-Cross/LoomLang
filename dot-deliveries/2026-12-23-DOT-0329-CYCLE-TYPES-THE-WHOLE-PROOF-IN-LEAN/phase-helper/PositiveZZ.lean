import KeyLex
namespace Construct

theorem phase_order_zero_zero (m i r n j s : Nat) (hr : 1 ≤ r) (hs : 1 ≤ s)
    (h : compare (key (.zero m i r)) (key (.zero n j s)) = .lt) :
    compare (key (phaseNext (.zero m i r))) (key (phaseNext (.zero n j s))) = .lt := by
  by_cases er : r=1 <;> by_cases es : s=1
  all_goals simp [phaseNext, er, es, key, tuple4_compare_lt] at h ⊢
  all_goals omega
#print axioms phase_order_zero_zero
end Construct
