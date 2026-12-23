import Lean.Elab.Command
import LoomE3.Decode
import ShortestShelf
open Lean Elab Command LoomE3
run_cmd do
  let text ← IO.FS.readFile "../inputs/examples/09-shortest-walk/program.json"
  let start := "{\"batch\":\"P\",\"start\":\"shelf\",\"context\":{\"admission\":\"A\",\"admission_map\":\"M\",\"build\":\"B\"," ++
    "\"descriptors\":{\"canonical\":\"K0\",\"hash\":\"H0\",\"profile\":\"a3b-pair\"},\"export\":\"b\",\"program\":\"P\"," ++
    "\"schedule\":\"no-external-interruption\",\"scope\":\"serial-root\"},\"admissions\":{\"h\":\"empty\"},\"offered\":[\"h\"]," ++
    "\"grant\":{\"W\":1000,\"C\":100},\"selection\":[\"check\",\"entry\",1],"
  let '{' :: members := text.toList.dropWhile Char.isWhitespace | throwError "the shelf's program 09 is no object"
  let d ← match Decode.document (start ++ String.ofList members) with
    | .ok d => pure d
    | .error e => throwError "the shelf's program 09 can't be read: {e}"
  let .ok s := d.start | throwError "the shelf's program 09 has no start"
  unless (repr s.program).pretty == (repr ShortestShelf.program).pretty do
    throwError "whole shelf mismatch: declarations {repr s.program.declared} versus {repr ShortestShelf.program.declared}; mismatches {(s.program.defs.zip ShortestShelf.program.defs).filterMap fun (a,b) => if (repr a).pretty == (repr b).pretty then none else some a.name}"
  logInfo m!"whole shelf: {s.program.defs.length} definitions compared including sites"
  for (i, wanted) in Edges.defs Edges.shelf do
    unless (s.program.defs[i]?.map fun x => (repr x).pretty) == some (repr wanted).pretty do
      throwError "Edges definition mismatch at {i}"
  logInfo "seven existing Edges definitions also matched"
