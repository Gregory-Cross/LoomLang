import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p1 : Returns program (Value.tuple [(Value.nat 3), (Value.nat 3), (Value.tuple [(Value.nat 6), (Value.nat 5), (Value.nat 3)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)])]) (.nat 1) ⟨6499,418⟩ := by
 apply returns_of_computed (n:=22000) (k:=⟨6499,418⟩)
 rfl
#print axioms p1
end LoomE4.Colour631
