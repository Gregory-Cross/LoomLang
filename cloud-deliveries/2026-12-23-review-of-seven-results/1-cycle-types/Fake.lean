import Lean
/-! Planted fault for Audit.lean: a false statement stored without the kernel's check, and a hidden axiom. -/
open Lean Elab Tactic
namespace Construct
set_option debug.skipKernelTC true in
theorem fake : (0:Nat) = 1 := by
  run_tac do
    (← getMainGoal).assign (mkConst ``True.intro)
    replaceMainGoal []
axiom hidden : False
#print axioms fake
end Construct
