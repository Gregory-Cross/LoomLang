import Carried.Audit06_07
import Carried.Planar.Proved
open Lean Elab Command LoomE4
run_cmd do
  same "11-planar-triangle" ShelfPlanar.program
#print axioms ShelfPlanar.rotationRun
#print axioms ShelfPlanar.enters_planar
