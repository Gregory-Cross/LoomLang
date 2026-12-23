import OrbitDef
import ShiftPeriod
namespace Construct
theorem orbit_valid (p:List Nat) (n m x y:Nat) (hp:IsPermutation n p) (hx:InRange n x)
    (hm:0<m) (h:cycleLen p x=m) (hy:y∈orbitList p m x) :
    InRange n y ∧ cycleLen p y=m := by
  obtain ⟨k,_,rfl⟩ := (orbit_mem _ _ _ _).mp hy
  exact ⟨iter_closed p n k x hp hx,shifted_cycleLen p n m x k hp hx hm h⟩
#print axioms orbit_valid
end Construct
