import Lean.Elab.Command
import LoomE3.Programs.Shortest.ShelfSound
import LoomE3.Decode
open Lean Elab Command LoomE3
-- Compare the complete decoder's resolved program (including all sites, entry and choice declarations).
-- The original file bytes are sealed independently; layout is not part of the Lean Program.
run_cmd do
  let text ← IO.FS.readFile "../../../examples/09-shortest-walk/program.json"
  let start := "{\"batch\":\"P\",\"start\":\"shelf\",\"context\":{\"admission\":\"A\",\"admission_map\":\"M\",\"build\":\"B\"," ++
    "\"descriptors\":{\"canonical\":\"K0\",\"hash\":\"H0\",\"profile\":\"a3b-pair\"},\"export\":\"b\",\"program\":\"P\"," ++
    "\"schedule\":\"no-external-interruption\",\"scope\":\"serial-root\"},\"admissions\":{\"h\":\"empty\"},\"offered\":[\"h\"]," ++
    "\"grant\":{\"W\":1000,\"C\":100},\"selection\":[\"check\",\"entry\",1],"
  let '{' :: members := text.toList.dropWhile Char.isWhitespace | throwError "shelf is no object"
  let d ← match Decode.document (start ++ String.ofList members) with
    | .ok d => pure d
    | .error _ => throwError "shelf decode failed"
  let .ok s := d.start | throwError "shelf has no start"
  unless d.grounds.isEmpty && (repr s.program).pretty == (repr ShortestShelf.program).pretty do
    throwError "full shelf program mismatch"
  logInfo m!"complete shelf matches: {s.program.defs.length} definitions"
#print axioms LoomE3.ShortestShelf.shelfShortestRun
