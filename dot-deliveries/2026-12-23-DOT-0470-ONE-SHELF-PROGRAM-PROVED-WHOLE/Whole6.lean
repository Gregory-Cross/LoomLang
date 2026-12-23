import Shelf
namespace LoomE3.Card470
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem whole6 : Returns shelf input6 (.case ⟨"shortest",1⟩ 0 (.tuple [.nat 3,.nat 0])) ⟨3678,222⟩ := by
  apply returns_of_computed (n := 10000) (k := ⟨1000000,1000000⟩)
  rfl
#print axioms whole6
end LoomE3.Card470
