import Lean.Elab.Command
import SquareGenerated
import Shelf.Pell.ShelfAudit
open Lean Elab Command LoomE3
run_cmd do
  let p ← match Shelf10.loadShelf (← IO.FS.readFile "square.json") with
    | .ok p => pure p
    | .error e => throwError "source read failed: {e}"
  unless decide ((@repr _ LoomE3.instReprProgram p).pretty =
      (@repr _ LoomE3.instReprProgram Generated.program).pretty) do
    throwError "generated Lean graph is not the same program"
  logInfo m!"Same program: {p.defs.length} definition."
