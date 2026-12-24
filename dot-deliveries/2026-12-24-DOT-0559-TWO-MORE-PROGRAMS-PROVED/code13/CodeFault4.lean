import CodeEntry
namespace LoomE3.ShelfCode.Fault4
open Invert CodeMath
set_option maxRecDepth 50000
set_option maxHeartbeats 10000000
def mutantBody : Expr := (.letIn ⟨"plain","s0"⟩ (.call ⟨"plain","s1"⟩ 14 [(.loc ⟨"plain","s2"⟩ 2), (.lit ⟨"plain","s3"⟩ (.nat 0)), (.lit ⟨"plain","s4"⟩ (.nat 1))]) (.caseOf ⟨"plain","s5"⟩ (.call ⟨"plain","s6"⟩ 0 [(.len ⟨"plain","s7"⟩ (.loc ⟨"plain","s8"⟩ 5)), (.loc ⟨"plain","s9"⟩ 0)]) ⟨"truth",2⟩ [(0,(.lit ⟨"plain","s10"⟩ (.case ⟨"truth",2⟩ 0 (.tuple [])))), (1,(.caseOf ⟨"plain","s11"⟩ (.call ⟨"plain","s12"⟩ 6 [(.get ⟨"plain","s13"⟩ (.loc ⟨"plain","s14"⟩ 6) (.lit ⟨"plain","s15"⟩ (.nat 0))), (.loc ⟨"plain","s16"⟩ 3)]) ⟨"truth",2⟩ [(0,(.lit ⟨"plain","s17"⟩ (.case ⟨"truth",2⟩ 0 (.tuple [])))), (1,(.caseOf ⟨"plain","s18"⟩ (.call ⟨"plain","s19"⟩ 0 [(.call ⟨"plain","s20"⟩ 9 [(.get ⟨"plain","s21"⟩ (.loc ⟨"plain","s22"⟩ 7) (.lit ⟨"plain","s23"⟩ (.nat 0))), (.loc ⟨"plain","s24"⟩ 4), (.lit ⟨"plain","s25"⟩ (.nat 0)), (.lit ⟨"plain","s26"⟩ (.nat 0))]), (.lit ⟨"plain","s27"⟩ (.nat 0))]) ⟨"truth",2⟩ [(0,(.lit ⟨"plain","s28"⟩ (.case ⟨"truth",2⟩ 0 (.tuple [])))), (1,(.caseOf ⟨"plain","s29"⟩ (.call ⟨"plain","s30"⟩ 18 [(.loc ⟨"plain","s31"⟩ 8), (.loc ⟨"plain","s32"⟩ 4), (.loc ⟨"plain","s33"⟩ 5), (.loc ⟨"plain","s34"⟩ 6), (.loc ⟨"plain","s35"⟩ 7), (.lit ⟨"plain","s36"⟩ (.nat 0)), (.lit ⟨"plain","s37"⟩ (.nat 1))]) ⟨"truth",2⟩ [(0,(.lit ⟨"plain","s38"⟩ (.case ⟨"code",4⟩ 0 (.tuple [])))), (1,(.cas ⟨"plain","s39"⟩ ⟨"code",4⟩ 0 (.lit ⟨"plain","s40"⟩ (.tuple []))))] none))] none))] none))] none))
def mutant : Program := { program with defs := program.defs.set 19 ⟨"plain", 5, .plain mutantBody⟩ }
def x : Value := .tuple [.nat 3,encMat [[1,1,1],[1,0,0]],.nat 3,.nat 0,.tuple [encVec [1,0],encVec [1,1,1]],encMat [[0,0,0],[1,1,1],[1,0,0],[0,1,1]]]
def result (P:Program) := (runFor P none 30000 (start x ⟨1000000,1000000⟩)).map Outcome.result
theorem lawful : result program = some (.returned (tv false)) := rfl
theorem mutatedFalseYes : result mutant = some (.returned yes) := rfl
#print axioms mutatedFalseYes
end LoomE3.ShelfCode.Fault4
