import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p18 : Returns program (Value.tuple [(Value.nat 4), (Value.nat 3), (Value.tuple [(Value.nat 14), (Value.nat 5), (Value.nat 3), (Value.nat 1)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2), (Value.nat 1)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 3)])]) (.nat 5) ⟨7784,497⟩ := by
 apply returns_of_computed (n:=26000) (k:=⟨7784,497⟩)
 rfl
#print axioms p18
end LoomE4.Colour631
