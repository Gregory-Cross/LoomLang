import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p13 : Returns program (Value.tuple [(Value.nat 4), (Value.nat 4), (Value.tuple [(Value.nat 14), (Value.nat 13), (Value.nat 11), (Value.nat 7)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2), (Value.nat 3)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2), (Value.nat 3)])]) (.nat 1) ⟨10028,643⟩ := by
 apply returns_of_computed (n:=33260) (k:=⟨10028,643⟩)
 rfl
#print axioms p13
end LoomE4.Colour631
