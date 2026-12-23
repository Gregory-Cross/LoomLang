import OrbitDef
import ModuloPeriod
namespace Construct
theorem orbit_transfer (p:List Nat) (m x y z:Nat) (hm:0<m)
    (hit:iter p m x=x) (hy:y∈orbitList p m x) (hz:z∈orbitList p m y) : z∈orbitList p m x := by
  obtain ⟨a,ha,rfl⟩ := (orbit_mem _ _ _ _).mp hy
  obtain ⟨b,hb,rfl⟩ := (orbit_mem _ _ _ _).mp hz
  apply (orbit_mem _ _ _ _).mpr
  exact ⟨(b+a)%m,Nat.mod_lt _ hm,by rw [←iter_mod_period p m (b+a) x hit,iter_add]⟩
#print axioms orbit_transfer
end Construct
