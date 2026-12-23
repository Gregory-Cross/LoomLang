import SuccessorClosed
import PeakEveryPeriod
import IterCommon
namespace Construct

theorem peak_image_injective (parts : List Nat) (p q : Point) (hp:p∈points parts) (hq:q∈points parts)
    (h:pointRank parts (successor parts p)=pointRank parts (successor parts q)) : p=q := by
  obtain ⟨m,hm,hp'⟩ := peak_every_point_returns parts p hp
  obtain ⟨n,hn,hq'⟩ := peak_every_point_returns parts q hq
  have e : value (peakWord parts) (pointRank parts p)=value (peakWord parts) (pointRank parts q) := by
    rw [value_peak_rank parts p hp,value_peak_rank parts q hq]
    exact h
  have hr := periodic_injective (peakWord parts) (pointRank parts p) (pointRank parts q) m n hm hn hp' hq' e
  exact rank0_injective parts p q hp hq (Nat.succ.inj hr)

theorem peak_permutation (parts : List Nat) : IsPermutation parts.sum (peakWord parts) := by
  unfold IsPermutation peakWord
  refine ⟨?_,?_,?_⟩
  · rw [List.length_map,points_length]
  · unfold List.Nodup
    rw [List.pairwise_map]
    apply List.Pairwise.imp_of_mem (p:=points_nodup parts)
    intro p q hp hq hn he
    exact hn (peak_image_injective parts p q hp hq he)
  · intro x hx
    obtain ⟨p,hp,rfl⟩ := List.mem_map.mp hx
    exact rank_bounds parts (successor parts p) (successor_closed parts p hp)
#print axioms peak_image_injective
#print axioms peak_permutation
end Construct
