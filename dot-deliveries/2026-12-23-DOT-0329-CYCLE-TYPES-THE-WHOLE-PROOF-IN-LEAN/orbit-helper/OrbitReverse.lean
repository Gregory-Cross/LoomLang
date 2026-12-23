import OrbitDef
import ModuloPeriod
namespace Construct
theorem orbit_reverse (p:List Nat) (m x y:Nat) (hm:0<m)
    (hit:iter p m x=x) (hy:y∈orbitList p m x) : x∈orbitList p m y := by
  obtain ⟨a,ha,rfl⟩ := (orbit_mem _ _ _ _).mp hy
  apply (orbit_mem _ _ _ _).mpr
  have he:iter p m (iter p a x)=iter p a x := by rw [←iter_add,Nat.add_comm,iter_add,hit]
  refine ⟨(m-a)%m,Nat.mod_lt _ hm,?_⟩
  rw [←iter_mod_period _ _ _ _ he,←iter_add]
  rw [show m-a+a=m by omega,hit]
#print axioms orbit_reverse
end Construct
