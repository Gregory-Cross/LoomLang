import Init
namespace PellGrant673
theorem next_growth (B K a p prev:Nat)
  (ha:a<2^B)(hp:p<2^K)(hr:prev<2^K):a*p+prev<2^(B+K):=by
  have h1:=Nat.mul_le_mul_left a (Nat.le_of_lt hp)
  calc
   a*p+prev < a*2^K+2^K := Nat.add_lt_add_of_le_of_lt h1 hr
   _ = (a+1)*2^K := by rw [Nat.add_mul]; simp
   _ ≤ 2^B*2^K := Nat.mul_le_mul_right _ (by omega)
   _ = 2^(B+K) := (Nat.pow_add 2 B K).symm
theorem recurrence_monotone (a p prev:Nat)(ha:1≤a):p≤a*p+prev:=by
  calc
   p=1*p:=by simp
   _≤a*p:=Nat.mul_le_mul_right _ ha
   _≤a*p+prev:=Nat.le_add_right _ _
theorem index_mono (f:Nat→Nat)(h:∀ i,f i≤f (i+1)) {i j:Nat}(hij:i≤j):f i≤f j:=by
  induction hij with
  | refl=>exact Nat.le_refl _
  | step hle ih=>exact Nat.le_trans ih (h _)
theorem finish_p_ge (p:Nat):p≤2*p*p+1:=by
  cases p with
  | zero=>simp
  | succ p=>
    have h:1≤2*(p+1):=by omega
    have h':(p+1)*1≤(p+1)*(2*(p+1)):=Nat.mul_le_mul_left _ h
    simpa [Nat.mul_assoc,Nat.mul_comm,Nat.mul_left_comm] using Nat.le_trans h' (Nat.le_add_right ((p+1)*(2*(p+1))) 1)
theorem finish_q_ge (p q:Nat)(hp:0<p):q≤2*p*q:=by
  have h:1≤2*p:=by omega
  simpa using Nat.mul_le_mul_right q h
theorem bound_to_final (f:Nat→Nat)(hstep:∀ i,f i≤f (i+1))(L X:Nat)(hf:f L≤X) :
    ∀ i,i≤L→f i≤X:=fun i hi=>Nat.le_trans (index_mono f hstep hi) hf
#print axioms next_growth
#print axioms recurrence_monotone
#print axioms index_mono
#print axioms finish_p_ge
#print axioms finish_q_ge
#print axioms bound_to_final
end PellGrant673
