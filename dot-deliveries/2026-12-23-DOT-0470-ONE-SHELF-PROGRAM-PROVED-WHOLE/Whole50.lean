import Shelf
namespace LoomE3.Card470
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem whole50 : Returns shelf plantInput (.case truth 0 .empty) ⟨3420,208⟩ := by
  apply returns_of_computed (n := 10000) (k := ⟨1000000,1000000⟩)
  rfl
#print axioms whole50
end LoomE3.Card470
