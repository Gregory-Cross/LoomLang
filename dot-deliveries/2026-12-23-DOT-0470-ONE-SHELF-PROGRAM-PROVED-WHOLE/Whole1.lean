import Shelf
namespace LoomE3.Card470
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem whole1 : Returns shelf input1 (.case truth 0 .empty) ⟨2970,175⟩ := by
  apply returns_of_computed (n := 10000) (k := ⟨1000000,1000000⟩)
  rfl
#print axioms whole1
end LoomE3.Card470
