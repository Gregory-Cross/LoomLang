import PeakNegativeLarge
import PeakTwoOrder
import PeakCrossA
import PeakCrossB
namespace Construct

def NegativeValid (p:Point) : Prop := NegativeLargeValid p ∨ negativeTwo p=true

theorem peak_negative_rank_mono (parts:List Nat) (p q:Point) (hp:p∈points parts) (hq:q∈points parts)
    (vp:NegativeValid p) (vq:NegativeValid q) (h:pointRank0 parts p < pointRank0 parts q) :
    pointRank0 parts (successor parts q) < pointRank0 parts (successor parts p) := by
  rcases vp with vp|vp
  · rcases vq with vq|vq
    · exact peak_negative_large_rank_mono parts p q hp hq vp vq h
    · exact peak_large_two_cross parts p q hp (List.mem_filter.mpr ⟨hq,vq⟩) vp h
  · rcases vq with vq|vq
    · exact peak_two_large_cross parts p q (List.mem_filter.mpr ⟨hp,vp⟩) hq vq h
    · exact peak_two_rank_mono parts p q (List.mem_filter.mpr ⟨hp,vp⟩) (List.mem_filter.mpr ⟨hq,vq⟩) h
#print axioms peak_negative_rank_mono
end Construct
