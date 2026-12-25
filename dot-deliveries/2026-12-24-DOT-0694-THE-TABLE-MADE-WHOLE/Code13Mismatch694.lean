import LoomE4.Edition3.Same
import Shelf4.Code.Program
namespace LoomE4.Edition3
theorem xor_rewritten694 : oldExpr LoomE4.ShelfCode.xorBody = false := rfl
theorem rewritten_not_old694 : oldProgram LoomE4.ShelfCode.program = false := by decide
theorem xor_no_preimage694 (e : Expr) : e.up ≠ LoomE4.ShelfCode.xorBody := by
  cases e <;> simp [Expr.up,LoomE4.ShelfCode.xorBody]
  case prim s op l r =>
    cases op <;> simp [PrimOp.up]
end LoomE4.Edition3
#print axioms LoomE4.Edition3.xor_rewritten694
#print axioms LoomE4.Edition3.rewritten_not_old694
#print axioms LoomE4.Edition3.xor_no_preimage694
