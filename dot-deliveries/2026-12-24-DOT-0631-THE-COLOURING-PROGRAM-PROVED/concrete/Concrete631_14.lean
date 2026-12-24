import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p14 : Returns program (Value.tuple [(Value.nat 3), (Value.nat 3), (Value.tuple [(Value.nat 8), (Value.nat 5), (Value.nat 3)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)])]) (.nat 3) ⟨1335,92⟩ := by
 apply returns_of_computed (n:=4100) (k:=⟨1335,92⟩)
 rfl
#print axioms p14
end LoomE4.Colour631
