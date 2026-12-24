import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p2 : Returns program (Value.tuple [(Value.nat 5), (Value.nat 3), (Value.tuple [(Value.nat 22), (Value.nat 13), (Value.nat 27), (Value.nat 22), (Value.nat 13)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2), (Value.nat 0), (Value.nat 1)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)])]) (.nat 1) ⟨11807,772⟩ := by
 apply returns_of_computed (n:=38360) (k:=⟨11807,772⟩)
 rfl
#print axioms p2
end LoomE4.Colour631
