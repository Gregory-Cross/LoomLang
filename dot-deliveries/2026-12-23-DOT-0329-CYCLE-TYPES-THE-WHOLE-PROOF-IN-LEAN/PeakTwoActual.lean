import PeakTwoStep
namespace Construct

theorem peak_actual_two (parts : List Nat) (p : Point) (hp:p∈orderedTwos parts) :
    iter (peakWord parts) 2 (pointRank parts p) = pointRank parts p ∧
      iter (peakWord parts) 1 (pointRank parts p) ≠ pointRank parts p := by
  have h0 := two_successor_index parts p hp
  have hp' : p∈points parts := (List.mem_filter.mp hp).1
  have hq' : successor parts p∈points parts := (List.mem_filter.mp h0.1).1
  have hper := two_successor_period parts p hp
  constructor
  · change value (peakWord parts) (value (peakWord parts) (pointRank parts p)) = pointRank parts p
    rw [value_peak_rank parts p hp',value_peak_rank parts _ hq',hper.1]
  · change value (peakWord parts) (pointRank parts p) ≠ pointRank parts p
    rw [value_peak_rank parts p hp']
    intro e
    exact hper.2 (rank0_injective parts _ _ hq' hp' (Nat.succ.inj e))
#print axioms peak_actual_two
end Construct
