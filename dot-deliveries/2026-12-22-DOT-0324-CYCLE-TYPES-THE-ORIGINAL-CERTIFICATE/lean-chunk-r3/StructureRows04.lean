import CertificateEdges
namespace StructureRows04
open CertificateCore
def phases : List Nat := [2,2,3,3,4,4,2,3,3,4,4,2,3,3,4,4,4,4,4,4,4,4,4,2,3,4,4,4,2,3,4,4,4,3,4,4,4]
def allowed (p : Nat) : List Nat := if p == 2 then [0,1,2,3,4,5,6] else if p == 3 then [2,3,4,5,6] else [3,4,5,6,7]
def after (o : Nat) : Nat := if o == 0 then 2 else if o == 1 || o == 2 then 3 else 4
theorem row_24 : (([(2,2),(3,35),(4,4),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,35),(4,4),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_24
theorem row_25 : (([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_25
theorem row_26 : (([(3,26),(4,4),(5,5),(6,4),(7,36)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,26),(4,4),(5,5),(6,4),(7,36)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_26
theorem row_27 : (([(3,9),(4,10),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,10),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_27
theorem row_28 : (([(0,0),(1,2),(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,0),(1,2),(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_28
theorem row_29 : (([(2,2),(3,10),(4,4),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,10),(4,4),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_29

end StructureRows04
