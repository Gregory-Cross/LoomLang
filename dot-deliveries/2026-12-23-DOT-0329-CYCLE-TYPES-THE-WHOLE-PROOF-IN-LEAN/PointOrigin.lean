import PartMembership
namespace Construct

theorem point_origin_all (parts : List Nat) (base : Nat) (p : Point) (hp : p∈allPoints parts base) :
    ∃ i m, parts[i]?=some m ∧ p∈partPoints m (base+i) := by
  induction parts generalizing base with
  | nil => contradiction
  | cons m ms ih =>
    change p∈partPoints m base ++ allPoints ms (base+1) at hp
    rcases List.mem_append.mp hp with h|h
    · refine ⟨0,m,rfl,?_⟩
      rw [Nat.add_zero]
      exact h
    · obtain ⟨i,v,hi,hv⟩ := ih (base+1) h
      refine ⟨i+1,v,hi,?_⟩
      have hEq : base+(i+1)=(base+1)+i := by omega
      rw [hEq]
      exact hv

theorem point_origin (parts : List Nat) (p : Point) (hp:p∈points parts) :
    ∃ i m, parts[i]?=some m ∧ p∈partPoints m i := by
  obtain ⟨i,m,hi,hm⟩ := point_origin_all parts 0 p ((points_perm parts).mem_iff.mp hp)
  rw [Nat.zero_add] at hm
  exact ⟨i,m,hi,hm⟩
#print axioms point_origin_all
#print axioms point_origin
end Construct
