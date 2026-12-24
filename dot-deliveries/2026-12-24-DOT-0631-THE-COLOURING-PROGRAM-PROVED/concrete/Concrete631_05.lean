import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p5 : Returns program (Value.tuple [(Value.nat 3), (Value.nat 3), (Value.tuple [(Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 1)]), (Value.tuple [(Value.nat 1), (Value.nat 0), (Value.nat 1)]), (Value.tuple [(Value.nat 1), (Value.nat 1), (Value.nat 0)])]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)])]) (.nat 2) ⟨71,7⟩ := by
 apply returns_of_computed (n:=1000) (k:=⟨71,7⟩)
 rfl
#print axioms p5
end LoomE4.Colour631
