import PrimeComplete679

namespace LoomE3.ShelfPrime

/-- Abstract counting induction for a prime tree. At each internal node a
distinguished direct child 2 is charged separately; the remaining children
form a forest. p is the parent prime and q the product of the other roots.
This relation expresses only the counting hypotheses, not the source check. -/
mutual
inductive CountTree679 : Nat → Nat → Nat → Prop where
  | leaf : CountTree679 2 1 0
  | node {p q l i} (h : CountForest679 q l i) (hp : 2*q≤p) :
      CountTree679 p (l+1) (i+1)
inductive CountForest679 : Nat → Nat → Nat → Prop where
  | nil : CountForest679 1 0 0
  | cons {p q l i l' i'} (t : CountTree679 p l i) (ts : CountForest679 q l' i') :
      CountForest679 (p*q) (l+l') (i+i')
end

theorem count_tree679 {p l i} (h : CountTree679 p l i) : 2^l≤p ∧ i≤l := by
  refine CountTree679.rec (motive_1:=fun p l i _=>2^l≤p∧i≤l)
    (motive_2:=fun p l i _=>2^l≤p∧i≤l) ?_ ?_ ?_ ?_ h
  · decide
  · intro p q l i _ hp ih
    constructor
    · rw [Nat.pow_succ,Nat.mul_comm]
      exact Nat.le_trans (Nat.mul_le_mul_left 2 ih.1) hp
    · omega
  · decide
  · intro p q l i l' i' _ _ h1 h2
    constructor
    · rw [Nat.pow_add]
      exact Nat.mul_le_mul h1.1 h2.1
    · omega

theorem count_nodes679 {p l i b} (h:CountTree679 p l i) (hb:p<2^b) :
    l+i≤2*(b-1) := by
  have hc:=count_tree679 h
  have hl:l<b:=by
    by_cases ht:l<b
    · exact ht
    · have hh : 2^b≤2^l:=Nat.pow_le_pow_right (by decide) (by omega)
      omega
  omega

#print axioms count_tree679
#print axioms count_nodes679
end LoomE3.ShelfPrime
