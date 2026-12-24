import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p8 : Returns program (Value.tuple [(Value.nat 3), (Value.nat 3), (Value.tuple [(Value.nat 6), (Value.nat 5), (Value.nat 3)]), (Value.tuple [(Value.nat 3), (Value.nat 1), (Value.nat 2)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)])]) (.nat 4) ⟨3448,224⟩ := by
 apply returns_of_computed (n:=11100) (k:=⟨3448,224⟩)
 rfl
#print axioms p8
end LoomE4.Colour631
