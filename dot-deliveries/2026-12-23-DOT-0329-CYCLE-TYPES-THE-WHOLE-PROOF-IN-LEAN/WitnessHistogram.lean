import InflatedParts
namespace Construct

theorem witness_periods_inflated (parts:List Nat) :
    ((labels parts.sum).map (cycleLen (witness parts))).Perm (inflated parts) := by
  let f := fun p:Point => cycleLen (witness parts) (reflectedLabel parts p)
  have perm1 := (reflected_labels_perm parts).map (cycleLen (witness parts))
  have perm2 := (points_perm parts).map f
  have he : (allPoints parts 0).map f = inflated parts := by
    apply map_allParts_constant
    intro i m hi p hp
    rw [Nat.zero_add] at hp
    exact witness_cycleLen_actual_part parts i m hi p hp
  rw [he] at perm2
  rw [List.map_map] at perm1
  exact perm1.symm.trans perm2
#print axioms witness_periods_inflated
end Construct
