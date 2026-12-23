import KeyGroup
import PeakPhase
import RankStrict
import SuccessorClosed
namespace Construct

theorem peak_two_large_cross (parts:List Nat) (p q:Point) (hp:p∈orderedTwos parts) (hq:q∈points parts)
    (vq:NegativeLargeValid q) (h:pointRank0 parts p < pointRank0 parts q) :
    pointRank0 parts (successor parts q) < pointRank0 parts (successor parts p) := by
  have hp' : p∈points parts := (List.mem_filter.mp hp).1
  have hk := rank_lt_key_lt parts p q hp' hq h
  have gp := two_key_group p (List.mem_filter.mp hp).2
  have gs := two_successor_group parts p hp
  apply key_lt_rank_lt parts _ _ (successor_closed parts q hq) (successor_closed parts p hp')
  cases q <;> simp [NegativeLargeValid] at vq
  case a m i =>
    have hp_lt : compare (key (.a m i)) (key p) = .lt := by
      apply tuple_first_lt
      change 2 < (key p).1
      rw [gp]; decide
    have hgt := Std.OrientedCmp.gt_of_lt (cmp := (compare : (Int×Int×Int×Int) → _ → _)) hp_lt
    rw [hgt] at hk
    contradiction
  case b m i =>
    apply tuple_first_lt
    change 1 < (key (successor parts p)).1
    rw [gs]; decide
#print axioms peak_two_large_cross
end Construct
