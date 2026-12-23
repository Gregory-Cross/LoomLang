import PeakNegative
import PeakSign
namespace Construct

theorem pos_sign_group (p:Point) (h:PositiveValid p) : sourceNegative p=false ∧ (key p).1≤1 := by
  cases p with
  | fixed i => exact ⟨rfl,by change (0:Int) ≤ 1; decide⟩
  | zero m i r => exact ⟨rfl,by change (1:Int)≤1; decide⟩
  | a m i => contradiction
  | b m i => contradiction
  | two i b => contradiction

theorem neg_sign_group (p:Point) (h:NegativeValid p) : sourceNegative p=true ∧ 2≤(key p).1 := by
  cases p with
  | fixed i => rcases h with h|h <;> contradiction
  | zero m i r => rcases h with h|h <;> contradiction
  | a m i => exact ⟨rfl,by change (2:Int)≤2; decide⟩
  | b m i => exact ⟨rfl,by change (2:Int)≤4; decide⟩
  | two i b => exact ⟨rfl,by change (2:Int)≤3; decide⟩
#print axioms pos_sign_group
#print axioms neg_sign_group
end Construct
