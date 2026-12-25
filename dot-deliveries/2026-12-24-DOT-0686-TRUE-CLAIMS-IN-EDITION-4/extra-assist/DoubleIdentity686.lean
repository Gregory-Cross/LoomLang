import OldBridge686
import Shelf.Double
namespace TrueClaims686
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
/- Independent resolved AST read from named examples/06-check-a-double/program.json. -/
def graph06 : LoomE4.Program :=
⟨[], [
⟨"main",1,.plain (.letIn ⟨"main","n"⟩ (.get ⟨"main","readN"⟩ (.loc ⟨"main","p0"⟩ 0) (.lit ⟨"main","idx0"⟩ (.nat 0))) (.letIn ⟨"main","q"⟩ (.get ⟨"main","readQ"⟩ (.loc ⟨"main","p1"⟩ 1) (.lit ⟨"main","idx1"⟩ (.nat 1))) (.caseOf ⟨"main","look"⟩ (.prim ⟨"main","test"⟩ .compare (.prim ⟨"main","calc"⟩ .add (.loc ⟨"main","q1"⟩ 0) (.loc ⟨"main","q2"⟩ 0)) (.loc ⟨"main","n1"⟩ 1)) ⟨"order",3⟩ [(1,(.lit ⟨"main","yes"⟩ (.case ⟨"truth",2⟩ 1 (.tuple []))))] (some (.lit ⟨"main","no"⟩ (.case ⟨"truth",2⟩ 0 (.tuple [])))))))⟩
],0⟩
theorem graph06_eq : OldBridge686.program LoomE3.ShelfDouble.program=graph06 := by rfl
#print axioms graph06_eq
end TrueClaims686
