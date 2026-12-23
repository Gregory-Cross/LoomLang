import RankLookup
import LengthCore
namespace Construct
theorem rank0_injective (parts : List Nat) (p q : Point)
    (hp : p ∈ points parts) (hq : q ∈ points parts)
    (h : pointRank0 parts p = pointRank0 parts q) : p = q := by
  have p1 := rank0_lookup parts p hp
  have q1 := rank0_lookup parts q hq
  rw [h] at p1
  exact Option.some.inj (p1.symm.trans q1)

theorem rank_bounds (parts : List Nat) (p : Point) (h : p ∈ points parts) :
    1 ≤ pointRank parts p ∧ pointRank parts p ≤ parts.sum := by
  unfold pointRank
  have h0 := rank0_in_bounds parts p h
  rw [points_length] at h0
  exact ⟨Nat.succ_pos _, h0⟩
#print axioms rank0_injective
#print axioms rank_bounds
end Construct
