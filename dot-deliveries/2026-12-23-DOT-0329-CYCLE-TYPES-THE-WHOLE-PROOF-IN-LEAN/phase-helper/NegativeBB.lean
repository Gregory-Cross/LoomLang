import KeyLex
namespace Construct

theorem phase_order_BB (m i n j : Nat) (hm:3≤m) (hn:3≤n)
    (h : compare (key (.b m i)) (key (.b n j)) = .lt) :
    compare (key (phaseNext (.b n j))) (key (phaseNext (.b m i))) = .lt := by
  simp [phaseNext,key,tuple4_compare_lt] at h ⊢
  omega
#print axioms phase_order_BB
end Construct
