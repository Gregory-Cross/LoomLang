import Construct
namespace Construct

theorem key_injective (p q : Point) (h : key p = key q) : p = q := by
  cases p <;> cases q <;> simp [key] at h
  all_goals try simp_all
  -- The two-point subcase contains the only Boolean coordinate.
  all_goals try (cases ‹Bool› <;> cases ‹Bool› <;> simp_all)
  all_goals omega
#print axioms key_injective
end Construct
