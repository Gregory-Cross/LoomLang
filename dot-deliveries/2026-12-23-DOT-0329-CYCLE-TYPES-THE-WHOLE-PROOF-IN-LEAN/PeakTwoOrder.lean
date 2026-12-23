import TwoOrder
import PeakTwoStep
import RankStrict
import SuccessorClosed
namespace Construct
open SignedOrder

theorem peak_two_rank_mono (parts:List Nat) (p q:Point) (hp:p∈orderedTwos parts) (hq:q∈orderedTwos parts)
    (h:pointRank0 parts p < pointRank0 parts q) :
    pointRank0 parts (successor parts q) < pointRank0 parts (successor parts p) := by
  have hp' : p∈points parts := (List.mem_filter.mp hp).1
  have hq' : q∈points parts := (List.mem_filter.mp hq).1
  have hi := twoKey_lt_index_lt parts p q hp hq (rank_lt_key_lt parts p q hp' hq' h)
  have hpi := two_successor_index parts p hp
  have hqi := two_successor_index parts q hq
  have hbound := twoIndex_bounds parts q hq
  rw [orderedTwos_even] at hbound
  have hrev := revPair_decreasing (twoCount parts) _ _ hi hbound
  have htwo : twoIndex parts (successor parts q) < twoIndex parts (successor parts p) := by
    rw [hpi.2,hqi.2]
    exact hrev
  exact key_lt_rank_lt parts _ _ (successor_closed parts q hq') (successor_closed parts p hp')
    (twoIndex_lt_key_lt parts _ _ hqi.1 hpi.1 htwo)
#print axioms peak_two_rank_mono
end Construct
