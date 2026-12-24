import Carried.Audit06_07
import LoomE4.Edition3.Entry
open Lean Elab Command LoomE4
run_cmd do
  for file in ["06-check-a-double","07-exact-difference","09-shortest-walk","11-planar-triangle","12-irreducible-polynomial","14-changing-table"] do
    let text ← IO.FS.readFile s!"../../../examples/{file}/program.json"
    let p ← match Reader.loadShelf text with
      | .ok p => pure p
      | .error e => throwError "{file}: {e}"
    unless Edition3.oldProgram p do throwError "{file}: later operation"
    logInfo m!"{file}: decoded entire graph, oldProgram=true"
#print axioms Edition3.oldProgram
#print axioms Edition3.up_onto
#print axioms Edition3.same_runs
#print axioms Edition3.same_entry
