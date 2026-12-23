import Shelf
namespace LoomE3.Card470
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem whole7 : Returns shelf input7 (.case truth 0 .empty) ⟨3022,183⟩ := by
  apply returns_of_computed (n := 10000) (k := ⟨1000000,1000000⟩)
  rfl
#print axioms whole7
end LoomE3.Card470
