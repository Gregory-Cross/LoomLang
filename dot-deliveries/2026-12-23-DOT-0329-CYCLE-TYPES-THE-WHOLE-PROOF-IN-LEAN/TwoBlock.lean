import TwoDef
namespace SignedOrder

theorem revPair_involution (k j : Nat) (h : j < 2*k) : revPair k (revPair k j) = j := by
  unfold revPair
  apply Nat.sub_sub_self
  exact Nat.le_sub_one_of_lt h

theorem revPair_inside (k j : Nat) (h : j < 2*k) : revPair k j < 2*k := by
  unfold revPair
  exact Nat.lt_of_le_of_lt (Nat.sub_le _ _) (Nat.sub_lt (Nat.zero_lt_of_lt h) Nat.one_pos)

theorem revPair_decreasing (k x y : Nat) (h : x < y) (hy : y < 2*k) :
    revPair k y < revPair k x := by
  unfold revPair
  have hx : x < 2*k-1 := Nat.lt_of_lt_of_le h (Nat.le_sub_one_of_lt hy)
  exact Nat.sub_lt_sub_left hx h
#print axioms revPair_involution
#print axioms revPair_inside
#print axioms revPair_decreasing
end SignedOrder
