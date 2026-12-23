import RepsMem
import OrbitNodup
namespace Construct
theorem blocks_nodup (n:Nat) (p:List Nat) (m:Nat) (hp:IsPermutation n p) (hm:0<m) :
    ∀ x∈periodReps n p m,(orbitList p m x).Nodup := by
  intro x hx
  obtain ⟨hr,hl,_⟩:=(periodReps_mem n p m x).mp hx
  exact orbit_nodup p n m x hp hr hm hl
#print axioms blocks_nodup
end Construct
