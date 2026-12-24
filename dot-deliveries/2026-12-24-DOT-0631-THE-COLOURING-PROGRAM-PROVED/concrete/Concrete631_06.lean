import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p6 : Returns program (Value.tuple [(Value.nat 3), (Value.nat 3), (Value.tuple [(Value.nat 7), (Value.nat 5), (Value.nat 3)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)])]) (.nat 3) ⟨2760,178⟩ := by
 apply returns_of_computed (n:=8900) (k:=⟨2760,178⟩)
 rfl
#print axioms p6
end LoomE4.Colour631
