import Lean.Elab.Command
import Document3
open LoomE3 Lean Elab Command
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
run_cmd do
 let getStart := fun file=>do
  let doc ← match Decode.document (← IO.FS.readFile file) with
    | .ok d=>pure d
    | .error e=>throwError "document refused: {e}"
  unless doc.grounds.isEmpty && doc.linkedGrounds.isEmpty do throwError "grounds"
  match doc.start with
   | .ok s=>pure s
   | .error e=>throwError "start refused: {e}"
 let old ← getStart "docs/rules-before.json"
 let new ← getStart "docs/rules-reordered.json"
 unless decide (old.program.entry=0 ∧ new.program.entry=1 ∧ reprStr old.program≠reprStr new.program) do throwError "indices did not move"
 let some a := runFor old.program old.schedule 100 (start old.input old.allowance) | throwError "old model step bound"
 let some b := runFor new.program new.schedule 100 (start new.input new.allowance) | throwError "new model step bound"
 unless decide (reprStr a.result=reprStr b.result ∧ a.bal=b.bal ∧ total a.trace=total b.trace) do throwError "result or price changed"
 logInfo "definition member reorder: entry 0 to 1 and graph changed, same result/balance/total for this source pair"
 match Decode.document (← IO.FS.readFile "docs/invalid-name.json") with
 | .error _=>logInfo "invalid renamed choice spelling refused by full reader (as expected)"
 | .ok _=>throwError "invalid renamed choice spelling unexpectedly read"
