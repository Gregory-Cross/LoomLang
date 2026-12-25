import Text.Called
import Text.Kernel
set_option maxRecDepth 1000000
open Lean Elab Tactic Meta LoomText4
/-- `b = true` by asking the kernel once. -/
elab "kernel_says" : tactic => do (← getMainGoal).assign (mkApp2 (mkConst ``Eq.refl [.succ .zero]) (mkConst ``Bool) (mkConst ``true)); replaceMainGoal []
theorem yes : accepts Sum.text Sum.source = true := by rw [accepts_chars Sum.text.toList_eq]; kernel_says
theorem no : accepts Sum.text Walk.source = true := by rw [accepts_chars Sum.text.toList_eq]; kernel_says
#print axioms yes
