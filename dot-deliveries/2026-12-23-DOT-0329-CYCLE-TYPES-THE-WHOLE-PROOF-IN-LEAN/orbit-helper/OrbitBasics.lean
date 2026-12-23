import OrbitDef
namespace Construct
theorem orbit_length (p:List Nat) (m x:Nat) : (orbitList p m x).length=m := by simp [orbitList]
theorem orbit_self (p:List Nat) (m x:Nat) (hm:0<m): x∈orbitList p m x := by
  exact (orbit_mem _ _ _ _).mpr ⟨0,hm,rfl⟩
#print axioms orbit_length
#print axioms orbit_self
end Construct
