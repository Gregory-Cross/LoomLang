import Lean.Elab.Command
import Document4
open LoomE4 Lean Elab Command
open LoomE4.Choices640
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
def swap (s:String):String := if s="planar" then "long-planar-label" else if s="long-planar-label" then "planar" else s
theorem swap_twice (s:String):swap (swap s)=s := by
 by_cases h:s="planar" <;> by_cases k:s="long-planar-label" <;> simp_all [swap]
def ren : Rename := ⟨swap,fun h=>by simpa only [swap_twice] using congrArg swap h,rfl,rfl,rfl⟩
run_cmd do
 let getStart := fun file=>do
  let doc ← match Decode.document (← IO.FS.readFile file) with
    | .ok d=>pure d
    | .error e=>throwError "document refused: {e}"
  unless doc.grounds.isEmpty && doc.linkedGrounds.isEmpty do throwError "grounds"
  match doc.start with
   | .ok s=>pure s
   | .error e=>throwError "start refused: {e}"
 for kind in ["analysis4","rules4"] do
  let old ← getStart s!"docs/{kind}-before.json"
  let new ← getStart s!"docs/{kind}-after.json"
  unless decide (reprStr new.program=reprStr (program ren old.program) ∧
    reprStr new.input=reprStr (val ren old.input) ∧ new.allowance=old.allowance ∧ new.schedule=old.schedule) do throwError "decoded starts not related"
  let some a := runFor old.program old.schedule 100 (start old.input old.allowance) | throwError "old model step bound"
  let some b := runFor new.program new.schedule 100 (start new.input new.allowance) | throwError "new model step bound"
  unless decide (reprStr b=reprStr (outcome ren a)) do throwError "logical outcomes not related"
  logInfo s!"E4 full decoder and finite model outcome matched: {kind}"
