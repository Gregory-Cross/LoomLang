import FirstReturn
namespace Construct
theorem range_find_props (f:Nat→Bool) (n s m:Nat)
    (h:(List.range' s n).find? f=some m) :
    s≤m ∧ m<s+n ∧ f m=true ∧ ∀ k,s≤k → k<m → f k=false := by
  induction n generalizing s with
  | zero => simp at h
  | succ n ih =>
    rw [List.range'_succ] at h
    by_cases hs:f s=true
    · rw [List.find?_cons_of_pos hs] at h
      have e:s=m := Option.some.inj h
      subst m
      refine ⟨Nat.le_refl _,by omega,hs,?_⟩
      intro k hk hk'; omega
    · have hs':f s=false := Bool.eq_false_iff.mpr hs
      rw [List.find?_cons_of_neg (by rw [hs']; decide)] at h
      obtain ⟨h1,h2,h3,h4⟩ := ih (s+1) h
      refine ⟨by omega,by omega,h3,?_⟩
      intro k hk hkm
      by_cases e:k=s
      · subst k; exact hs'
      · exact h4 k (by omega) hkm

#print axioms range_find_props
end Construct
