import RankLabel
import SortedPoints
namespace Construct

theorem rank0_read (parts : List Nat) (p : Point) (hp : p ∈ points parts) :
    (points parts)[pointRank0 parts p]'(rank0_in_bounds parts p hp) = p :=
  Option.some.inj ((List.getElem?_eq_getElem (rank0_in_bounds parts p hp)).symm.trans (rank0_lookup parts p hp))

theorem sorted_rank_order (parts : List Nat) (p q : Point) (hp : p ∈ points parts) (hq : q ∈ points parts)
    (h : pointRank0 parts p < pointRank0 parts q) :
    compare (key p) (key q) != .gt := by
  have h0 := (List.pairwise_iff_getElem.mp (points_sorted parts)) (pointRank0 parts p) (pointRank0 parts q)
    (rank0_in_bounds parts p hp) (rank0_in_bounds parts q hq) h
  rw [rank0_read parts p hp,rank0_read parts q hq] at h0
  exact h0

theorem key_lt_rank_lt (parts : List Nat) (p q : Point) (hp : p ∈ points parts) (hq : q ∈ points parts)
    (h : compare (key p) (key q) = .lt) : pointRank0 parts p < pointRank0 parts q := by
  rcases Nat.lt_trichotomy (pointRank0 parts p) (pointRank0 parts q) with hl | he | hg
  · exact hl
  · have hpeq := rank0_injective parts p q hp hq he
    subst q
    rw [Std.ReflOrd.compare_self] at h
    contradiction
  · have hqle := sorted_rank_order parts q p hq hp hg
    have nh := Std.OrientedCmp.gt_of_lt (cmp := (compare : (Int × Int × Int × Int) → _ → _)) h
    rw [nh] at hqle
    contradiction
#print axioms rank0_read
#print axioms sorted_rank_order
#print axioms key_lt_rank_lt
end Construct
