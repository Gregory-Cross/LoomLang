import PriceJoin631
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
theorem price_empty : Returns program (enc 0 0 [] [] []) (.nat 1) ⟨900,68⟩ := by
 apply returns_of_computed (n:=1000) (k:=⟨900,68⟩)
 rfl
#print axioms price_empty
end LoomE4.Colour631
