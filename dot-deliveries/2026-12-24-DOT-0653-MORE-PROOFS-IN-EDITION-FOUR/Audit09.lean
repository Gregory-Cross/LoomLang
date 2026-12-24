import Carried.Audit06_07
import Carried.Walk.Trichotomy
open Lean Elab Command LoomE4
run_cmd do
  same "09-shortest-walk" ShortestShelf.program
#print axioms ShortestShelf.shelfShortestRun
#print axioms ShortestShelf.shelfNoPathRun
#print axioms ShortestShelf.shelfNegativeRun
#print axioms ShortestShelf.graphTrichotomy
