import Graph20
import Shelf4.Prime.Program
open Lean Elab Command LoomE4
run_cmd do
 let p ← match Graph668Reader.readGraph (← IO.FS.readFile "graph08.json") with
  | .ok p => pure p
  | .error e => throwError "graph parse failed: {e}"
 unless decide ((@repr _ LoomE4.instReprProgram p).pretty = (@repr _ LoomE4.instReprProgram LoomE4.Generated.program).pretty) do throwError "graph differs"
 logInfo m!"actual complete graph agrees: {p.defs.length} definitions"
