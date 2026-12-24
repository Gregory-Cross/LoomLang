import CodeEntry
namespace LoomE3.ShelfCode
open Invert CodeMath
set_option maxRecDepth 50000
set_option maxHeartbeats 10000000

def actualInput1 : Value :=
  .tuple [.nat 3,encMat [[1,1,1]],.nat 3,.nat 0,.tuple [encVec [1],encVec [1,1,1]],encMat [[0,0,0],[1,1,1]]]

theorem exampleReturned :
    (runFor program none 30000 (start actualInput1 ⟨1000000,1000000⟩)).map Outcome.result =
      some (.returned yes) := rfl

theorem exampleActual : ∃ out, Runs program none actualInput1 ⟨1000000,1000000⟩ out ∧ out.result=.returned yes := by
  have h := exampleReturned
  generalize he : runFor program none 30000 (start actualInput1 ⟨1000000,1000000⟩) = o at h
  cases o with
  | none => cases h
  | some o => exact ⟨o,runFor_ends he,Option.some.inj h⟩

#print axioms exampleActual
end LoomE3.ShelfCode
