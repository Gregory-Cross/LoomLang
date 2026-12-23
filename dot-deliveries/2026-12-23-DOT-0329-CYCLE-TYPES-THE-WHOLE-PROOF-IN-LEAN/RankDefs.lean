import Construct
namespace Construct

-- Label an actual point by its one-based rank in the actual sorted point list.
def pointRank0 (parts : List Nat) (p : Point) : Nat :=
  (points parts).findIdx (fun q => decide (q = p))
def pointRank (parts : List Nat) (p : Point) : Nat := pointRank0 parts p + 1

theorem rank_exists (parts : List Nat) (p : Point) (h : p ∈ points parts) :
    ∃ q ∈ points parts, decide (q = p) = true := ⟨p,h,decide_eq_true rfl⟩

theorem rank0_in_bounds (parts : List Nat) (p : Point) (h : p ∈ points parts) :
    pointRank0 parts p < (points parts).length :=
  List.findIdx_lt_length_of_exists (rank_exists parts p h)

#print axioms rank_exists
#print axioms rank0_in_bounds
end Construct
