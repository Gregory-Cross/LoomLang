import PointDefs
namespace Construct

def isTwo : Point → Bool
  | .two _ _ => true
  | _ => false

def twos (parts : List Nat) : List Point := (points parts).filter isTwo

def twoCount (parts : List Nat) : Nat := (parts.filter (· == 2)).length

theorem pointAt_isTwo (m id i : Nat) : isTwo (pointAt m id i) = (m == 2) := by
  unfold pointAt
  by_cases h1 : m=1
  · subst m; rfl
  by_cases h2 : m=2
  · subst m; rfl
  have he : (m == 2) = false := by simp [h2]
  simp only [beq_iff_eq,if_neg h1,if_neg h2,he,Bool.false_eq_true,if_false]
  split <;> try rfl
  split <;> rfl
#print axioms pointAt_isTwo
end Construct
