import Graph13_646
import Shelf.Planar.Program
open Lean Elab Command LoomE3
run_cmd do
 let p ← match LoomE3.Bind646.loadShelf (← IO.FS.readFile "graph11.json") with
  | .ok p => pure p
  | .error e => throwError "graph parse failed: {e}"
 unless decide ((@repr _ LoomE3.instReprProgram p).pretty = (@repr _ LoomE3.instReprProgram ShelfPlanar.program).pretty) do throwError "graph differs"
 logInfo m!"exact complete graph agrees: {p.defs.length} definitions"
