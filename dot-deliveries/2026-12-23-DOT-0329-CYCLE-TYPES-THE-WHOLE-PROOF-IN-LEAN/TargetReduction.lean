import WitnessPeriodCount
namespace Construct

-- The sole remaining universal lemma. This is an explicit hypothesis, not an axiom.
def OrbitCountLaw : Prop := ∀ (n:Nat) (p:List Nat), IsPermutation n p → ∀ m:Nat, 0<m →
    ((labels n).map (cycleLen p)).count m=m*(cycleType p).count m

theorem cycleType_from_count_law (law:OrbitCountLaw) (parts:List Nat)
    (hp:∀ m∈parts,0<m) : (cycleType (witness parts)).Perm parts := by
  apply List.perm_iff_count.mpr
  intro m
  by_cases hm:0<m
  · have h:=law parts.sum (witness parts) (witness_permutation parts) m hm
    rw [witness_period_count] at h
    exact Nat.eq_of_mul_eq_mul_left hm h.symm
  · have e:m=0 := by omega
    subst m
    have h0:0∉parts := fun h=>Nat.lt_irrefl 0 (hp 0 h)
    rw [List.count_eq_zero_of_not_mem (witness_no_zero_cycle parts hp),List.count_eq_zero_of_not_mem h0]

theorem target_from_count_law (law:OrbitCountLaw) : Target := by
  intro n parts hn hp
  have h:=witness_core n parts hp
  exact ⟨h.1,cycleType_from_count_law law parts hp.1,h.2⟩
#print axioms cycleType_from_count_law
#print axioms target_from_count_law
end Construct
