import FirstReturn
import PeakExactPartPeriod
import PeakPermutation
namespace Construct

theorem part_le_sum (parts:List Nat) (m:Nat) (h:m∈parts) : m≤parts.sum := by
  induction parts with
  | nil => contradiction
  | cons a as ih =>
    rcases List.mem_cons.mp h with rfl|ht
    · exact Nat.le_add_right _ _
    · exact Nat.le_trans (ih ht) (Nat.le_add_left _ _)

theorem peak_cycleLen_actual_part (parts:List Nat) (i m:Nat) (hi:parts[i]?=some m)
    (p:Point) (hp:p∈partPoints m i) : cycleLen (peakWord parts) (pointRank parts p)=m := by
  have hper := peak_exact_part_period parts i m hi p hp
  have hpos : 0<m := by
    cases m with
    | zero => contradiction
    | succ m => exact Nat.succ_pos _
  have hmem : m∈parts := List.mem_of_getElem? hi
  have hl : m≤(peakWord parts).length := by rw [(peak_permutation parts).1]; exact part_le_sum parts m hmem
  exact cycleLen_first_return _ _ _ hpos hl hper.1 hper.2
#print axioms part_le_sum
#print axioms peak_cycleLen_actual_part
end Construct
