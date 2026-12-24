import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p3 : Returns program (Value.tuple [(Value.nat 8), (Value.nat 3), (Value.tuple [(Value.nat 182), (Value.nat 109), (Value.nat 219), (Value.nat 182), (Value.nat 109), (Value.nat 219), (Value.nat 182), (Value.nat 109)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2), (Value.nat 0), (Value.nat 1), (Value.nat 2), (Value.nat 0), (Value.nat 1)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)])]) (.nat 1) ⟨25008,1698⟩ := by
 apply returns_of_computed (n:=74600) (k:=⟨25008,1698⟩)
 rfl
#print axioms p3
end LoomE4.Colour631
