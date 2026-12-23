import Shelf
namespace LoomE3.Card470
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem whole0 : Returns shelf input0 (.case ⟨"shortest",1⟩ 0 (.tuple [.nat 0,.nat 0])) ⟨3587,211⟩ := by
  apply returns_of_computed (n := 10000) (k := ⟨1000000,1000000⟩)
  rfl
#print axioms whole0
end LoomE3.Card470
