import Shelf4.Carry
import Shelf.Code.Program
import Shelf4.Code.Program
namespace LoomE3
set_option maxRecDepth 100000
/-- The actual Carry image of E3 code13 differs from the native-XOR E4 graph
at definition index3. This comparison is not any evaluator test. -/
theorem code13_definition_diff :
    ShelfCode.program.on4.defs[3]? ≠ LoomE4.ShelfCode.program.defs[3]? := by
  intro h
  change some ShelfCode.xorDef.on4 = some LoomE4.ShelfCode.xorDef at h
  have hb := congrArg LoomE4.Def.body (Option.some.inj h)
  change LoomE4.Body.plain ShelfCode.xorBody.on4 = LoomE4.Body.plain LoomE4.ShelfCode.xorBody at hb
  have he := LoomE4.Body.plain.inj hb
  simp [ShelfCode.xorBody,LoomE4.ShelfCode.xorBody,Expr.on4] at he
theorem code13_actual_graph_diff :
    ShelfCode.program.on4 ≠ LoomE4.ShelfCode.program := by
  intro h
  exact code13_definition_diff (congrArg (fun p : LoomE4.Program => p.defs[3]?) h)
end LoomE3
#print axioms LoomE3.code13_definition_diff
#print axioms LoomE3.code13_actual_graph_diff
