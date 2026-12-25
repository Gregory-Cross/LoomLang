import Lean.Elab.Command
import Shelf.Pell.ShelfAudit
open LoomE3 Lean Elab Command
set_option maxRecDepth 20000
set_option maxHeartbeats 10000000
run_cmd do
  let p ← match Shelf10.loadShelf (← IO.FS.readFile "GraphE3.json") with
    | .ok p => pure p
    | .error e => throwError "E3 graph can't be read: {e}"
  unless decide ((@repr _ LoomE3.instReprProgram p).pretty = (@repr _ LoomE3.instReprProgram Shelf10.shelf).pretty) do throwError "different E3 graph"
  logInfo m!"PASS complete decoded E3 program representation: {p.defs.length} definitions"
