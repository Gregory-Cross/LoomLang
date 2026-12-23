import KeyGroup
import PeakPhase
import RankStrict
import SuccessorClosed
namespace Construct

theorem peak_large_two_cross (parts:List Nat) (p q:Point) (hp:p∈points parts) (hq:q∈orderedTwos parts)
    (vp:NegativeLargeValid p) (h:pointRank0 parts p < pointRank0 parts q) :
    pointRank0 parts (successor parts q) < pointRank0 parts (successor parts p) := by
  have hq' : q∈points parts := (List.mem_filter.mp hq).1
  have hk := rank_lt_key_lt parts p q hp hq' h
  have gq := two_key_group q (List.mem_filter.mp hq).2
  have gs := two_successor_group parts q hq
  apply key_lt_rank_lt parts _ _ (successor_closed parts q hq') (successor_closed parts p hp)
  cases p <;> simp [NegativeLargeValid] at vp
  case a m i =>
    apply tuple_first_lt
    change (key (successor parts q)).1 < 4
    rw [gs]; decide
  case b m i =>
    have hq_lt : compare (key q) (key (.b m i)) = .lt := by
      apply tuple_first_lt
      change (key q).1 < 4
      rw [gq]; decide
    have hgt := Std.OrientedCmp.gt_of_lt (cmp := (compare : (Int×Int×Int×Int) → _ → _)) hq_lt
    rw [hgt] at hk
    contradiction
#print axioms peak_large_two_cross
end Construct
