import PeakPhase
import RankStrict
import SuccessorClosed
namespace Construct
theorem peak_negative_large_rank_mono (parts:List Nat) (p q:Point) (hp:p∈points parts) (hq:q∈points parts)
    (vp:NegativeLargeValid p) (vq:NegativeLargeValid q) (h:pointRank0 parts p < pointRank0 parts q) :
    pointRank0 parts (successor parts q) < pointRank0 parts (successor parts p) := by
  apply key_lt_rank_lt parts _ _ (successor_closed parts q hq) (successor_closed parts p hp)
  rw [successor_negative_large parts p vp,successor_negative_large parts q vq]
  exact phase_order_negative_large p q vp vq (rank_lt_key_lt parts p q hp hq h)

#print axioms peak_negative_large_rank_mono
end Construct
