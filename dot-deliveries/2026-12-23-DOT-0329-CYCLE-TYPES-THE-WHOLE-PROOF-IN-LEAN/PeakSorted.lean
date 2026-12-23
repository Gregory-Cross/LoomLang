import PeakPositive
import PeakRankIndex
import RankStrict
import KeyGroup
namespace Construct

theorem ordered_successors (parts:List Nat) (p q:Point) (hp:p∈points parts) (hq:q∈points parts)
    (hr:pointRank0 parts p<pointRank0 parts q) :
    SignedBefore (bits parts) (pointRank parts (successor parts p)) (pointRank parts (successor parts q)) := by
  unfold SignedBefore
  rw [sign_rank_successor parts p hp,sign_rank_successor parts q hq]
  have vp:PositiveValid p ∨ NegativeValid p := points_valid parts p hp
  have vq:PositiveValid q ∨ NegativeValid q := points_valid parts q hq
  rcases vp with vp|vp <;> rcases vq with vq|vq
  · rw [(pos_sign_group p vp).1,(pos_sign_group q vq).1]
    apply Or.inr
    exact Nat.succ_lt_succ (peak_positive_rank_mono parts p q hp hq vp vq hr)
  · rw [(pos_sign_group p vp).1,(neg_sign_group q vq).1]
    exact Or.inl rfl
  · have hk := tuple_first_lt (key q) (key p) (Int.lt_of_le_of_lt (pos_sign_group q vq).2 (Int.lt_of_lt_of_le (by decide : (1:Int)<2) (neg_sign_group p vp).2))
    have hreverse := key_lt_rank_lt parts q p hq hp hk
    exact False.elim ((Nat.lt_asymm hr) hreverse)
  · rw [(neg_sign_group p vp).1,(neg_sign_group q vq).1]
    exact ⟨rfl,Nat.succ_lt_succ (peak_negative_rank_mono parts p q hp hq vp vq hr)⟩
#print axioms ordered_successors
end Construct
