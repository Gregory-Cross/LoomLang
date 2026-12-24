import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p10 : Returns program (Value.tuple [(Value.nat 3), (Value.nat 3), (Value.tuple [(Value.nat 6), (Value.nat 5), (Value.nat 3)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)]), (Value.tuple [(Value.nat 0), (Value.nat 0), (Value.nat 2)])]) (.nat 5) ⟨6185,398⟩ := by
 apply returns_of_computed (n:=20820) (k:=⟨6185,398⟩)
 rfl
#print axioms p10
end LoomE4.Colour631
