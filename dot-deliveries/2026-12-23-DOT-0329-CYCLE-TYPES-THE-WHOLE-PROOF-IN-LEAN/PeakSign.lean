import PointValid
import PeakTwoStep
import PeakZeroSign
namespace Construct

theorem predecessor_sign_correct (parts:List Nat) (p:Point) (hp:p∈points parts) :
    predecessorNegative (successor parts p) = sourceNegative p := by
  cases p with
  | fixed i => rfl
  | a m i => rfl
  | b m i => unfold successor phaseNext predecessorNegative sourceNegative; simp
  | two i b =>
    have h : Point.two i b ∈ orderedTwos parts := List.mem_filter.mpr ⟨hp,rfl⟩
    have ht := List.mem_filter.mp (two_successor_index parts _ h).1
    exact predNeg_of_two _ ht.2
  | zero m i r =>
    have valid := points_valid parts (.zero m i r) hp
    have hv : 3≤m ∧ 1≤r ∧ r≤m-2 := by
      unfold ValidPoint PositiveValid NegativeLargeValid negativeTwo at valid
      simpa using valid
    exact zero_sign_correct parts m i r hv
#print axioms predecessor_sign_correct
end Construct
