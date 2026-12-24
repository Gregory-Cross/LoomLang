import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem p17 : Returns program (Value.tuple [(Value.nat 4), (Value.nat 3), (Value.tuple [(Value.nat 14), (Value.nat 5), (Value.nat 3), (Value.nat 1)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2), (Value.nat 1)]), (Value.tuple [(Value.nat 0), (Value.nat 1), (Value.nat 2)])]) (.nat 1) ⟨8599,548⟩ := by
 apply returns_of_computed (n:=29060) (k:=⟨8599,548⟩)
 rfl
#print axioms p17
end LoomE4.Colour631
