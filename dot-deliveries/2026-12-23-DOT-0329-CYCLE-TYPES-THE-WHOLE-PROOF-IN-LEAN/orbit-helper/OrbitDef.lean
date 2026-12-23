import Construct
namespace Construct
def orbitList (p:List Nat) (m x:Nat) : List Nat := (List.range m).map (fun k=>iter p k x)
theorem orbit_mem (p:List Nat) (m x y:Nat) : y∈orbitList p m x ↔ ∃ k,k<m ∧ iter p k x=y := by
  unfold orbitList; simp only [List.mem_map,List.mem_range]
#print axioms orbit_mem
end Construct
