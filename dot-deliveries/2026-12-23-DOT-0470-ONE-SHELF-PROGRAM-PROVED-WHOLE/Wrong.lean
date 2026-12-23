import Shelf
import Math
namespace LoomE3.Card470
set_option maxRecDepth 100000
set_option maxHeartbeats 0

/-- This exact accepted return refutes the mathematical promise on the named two-edge graph.
This links a computed program outcome to the separately proved mathematical counterexample;
no all-input refinement premise is assumed. -/
theorem badNotSound : ¬ (Returns badShelf plantInput
    (.case ⟨"shortest",1⟩ 0 (.tuple [.nat 2,.nat 0])) ⟨4430,267⟩ →
    Card470Math.Walk Card470Math.plantGraph 1 2 2 ∧
        ∀ c, Card470Math.Walk Card470Math.plantGraph 1 2 c → 2 ≤ c) := by
  intro h
  apply Card470Math.plantWrong
  apply h
  apply returns_of_computed (n := 10000) (k := ⟨1000000,1000000⟩)
  rfl

#print axioms badNotSound
end LoomE3.Card470
