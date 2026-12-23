import LabelsMem
import RepsMem
import OrbitCover
namespace Construct
theorem blocks_cover (n:Nat) (p:List Nat) (m:Nat) (hp:IsPermutation n p) (hm:0<m) :
    ∀ x,x∈periodLabels n p m ↔ x∈(periodReps n p m).flatMap (orbitList p m) := by
  intro x
  rw [periodLabels_mem,List.mem_flatMap]
  constructor
  · rintro ⟨hx,h⟩
    obtain ⟨y,hy,hyl,hr,ho⟩:=orbit_cover p n m x hp hx hm h
    exact ⟨y,(periodReps_mem n p m y).mpr ⟨hy,hyl,hr⟩,ho⟩
  · rintro ⟨y,hy,ho⟩
    obtain ⟨hyr,hyl,_⟩:=(periodReps_mem n p m y).mp hy
    exact orbit_valid p n m y x hp hyr hm hyl ho
#print axioms blocks_cover
end Construct
