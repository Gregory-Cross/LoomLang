import PeakGroupClass
import RankOrder
import SignedOrder
namespace Construct

theorem rank_at_index (parts:List Nat) (i:Nat) (hi:i<(points parts).length) :
    pointRank0 parts (points parts)[i]=i := by
  let p := (points parts)[i]
  have hp : p∈points parts := List.getElem_mem hi
  have hr := rank0_in_bounds parts p hp
  have he := rank0_read parts p hp
  rcases Nat.lt_trichotomy (pointRank0 parts p) i with h|h|h
  · have ne := (List.pairwise_iff_getElem.mp (points_nodup parts)) _ _ hr hi h
    exact False.elim (ne he)
  · exact h
  · have ne := (List.pairwise_iff_getElem.mp (points_nodup parts)) _ _ hi hr h
    exact False.elim (ne he.symm)

theorem sign_rank (parts:List Nat) (p:Point) (hp:p∈points parts) :
    signAt (bits parts) (pointRank parts p)=predecessorNegative p := by
  unfold signAt bits pointRank
  rw [Nat.add_sub_cancel,List.getElem?_map,rank0_lookup parts p hp]
  rfl

theorem sign_rank_successor (parts:List Nat) (p:Point) (hp:p∈points parts) :
    signAt (bits parts) (pointRank parts (successor parts p))=sourceNegative p := by
  rw [sign_rank parts _ (successor_closed parts p hp),predecessor_sign_correct parts p hp]
#print axioms rank_at_index
#print axioms sign_rank
#print axioms sign_rank_successor
end Construct
