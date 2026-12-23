import LargeCycleDefs
namespace Construct

theorem phaseNext_cycleAt (m id j : Nat) (hm : 3 ≤ m) (hj : j < m) :
    phaseNext (cycleAt m id j) = cycleAt m id ((j+1)%m) := by
  by_cases h0 : j=0
  · subst j
    have h : (0+1)%m = 1 := Nat.mod_eq_of_lt (by omega)
    rw [h]
    rfl
  by_cases h1 : j=1
  · subst j
    have h : (1+1)%m = 2 := Nat.mod_eq_of_lt (by omega)
    rw [h]
    rfl
  by_cases hlast : j+1=m
  · have hdiff : m-j = 1 := by omega
    rw [hlast, Nat.mod_self]
    simp only [cycleAt,beq_iff_eq,if_neg h0,if_neg h1,if_pos rfl,phaseNext,hdiff,if_true]
  · have hn : j+1 < m := by omega
    have h2 : j+1 ≠ 0 := by omega
    have h3 : j+1 ≠ 1 := by omega
    have hr : m-j ≠ 1 := by omega
    rw [Nat.mod_eq_of_lt hn]
    simp only [cycleAt,beq_iff_eq,if_neg h0,if_neg h1,if_neg h2,if_neg h3,phaseNext,if_neg hr]
    rw [Nat.sub_sub]
#print axioms phaseNext_cycleAt
end Construct
