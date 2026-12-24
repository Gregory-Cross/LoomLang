import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p4 : Returns program (Value.tuple [(Value.nat 12), (Value.nat 3), (Value.tuple [(Value.nat 3510), (Value.nat 2925), (Value.nat 1755), (Value.nat 3510), (Value.nat 2925), (Value.nat 1755), (Value.nat 3510), (Value.nat 2925), (Value.nat 1755), (Value.nat 3510), (Value.nat 2925), (Value.nat 1755)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2), (Value.nat 0), (Value.nat 1), (Value.nat 2), (Value.nat 0), (Value.nat 1), (Value.nat 2), (Value.nat 0), (Value.nat 1), (Value.nat 2)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)])]) (.nat 1) ⟨52605,3898⟩ := by
 apply returns_of_computed (n:=144580) (k:=⟨52605,3898⟩)
 rfl
#print axioms p4
end LoomE4.Colour631
