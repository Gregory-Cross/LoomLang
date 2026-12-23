import PeakPhase
import RankStrict
import SuccessorClosed
namespace Construct
theorem peak_positive_rank_mono (parts:List Nat) (p q:Point) (hp:p∈points parts) (hq:q∈points parts)
    (vp:PositiveValid p) (vq:PositiveValid q) (h:pointRank0 parts p < pointRank0 parts q) :
    pointRank0 parts (successor parts p) < pointRank0 parts (successor parts q) := by
  apply key_lt_rank_lt parts _ _ (successor_closed parts p hp) (successor_closed parts q hq)
  rw [successor_positive parts p vp,successor_positive parts q vq]
  exact phase_order_positive p q vp vq (rank_lt_key_lt parts p q hp hq h)


#print axioms peak_positive_rank_mono
end Construct
