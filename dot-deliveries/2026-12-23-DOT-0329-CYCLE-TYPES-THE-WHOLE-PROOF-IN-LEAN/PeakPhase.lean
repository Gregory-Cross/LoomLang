import PointValid
import PeakDefs
namespace Construct
theorem successor_positive (parts:List Nat) (p:Point) (h:PositiveValid p) : successor parts p = phaseNext p := by
  cases p <;> simp [PositiveValid] at h <;> rfl

theorem successor_negative_large (parts:List Nat) (p:Point) (h:NegativeLargeValid p) : successor parts p = phaseNext p := by
  cases p <;> simp [NegativeLargeValid] at h <;> rfl


#print axioms successor_positive
#print axioms successor_negative_large
end Construct
