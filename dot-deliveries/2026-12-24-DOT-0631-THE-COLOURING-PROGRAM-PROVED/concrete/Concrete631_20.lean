import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p20 : Returns program (Value.tuple [(Value.nat 5), (Value.nat 3), (Value.tuple [(Value.nat 18), (Value.nat 5), (Value.nat 10), (Value.nat 20), (Value.nat 9)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 0), (Value.nat 1), (Value.nat 2)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)])]) (.nat 5) ⟨10881,705⟩ := by
 apply returns_of_computed (n:=35240) (k:=⟨10881,705⟩)
 rfl
#print axioms p20
end LoomE4.Colour631
