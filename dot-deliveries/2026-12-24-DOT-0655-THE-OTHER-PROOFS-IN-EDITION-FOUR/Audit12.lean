import Carried.Audit06_07
import Carried.Poly.Proved
open Lean Elab Command LoomE4
run_cmd do
  same "12-irreducible-polynomial" Poly12.Generated.program
#print axioms ShelfPoly.irreducibleRun
#print axioms ShelfPoly.yes_iff_good
#print axioms ShelfPoly.accepts
#print axioms ShelfPoly.returns1
#print axioms ShelfPoly.returns2
