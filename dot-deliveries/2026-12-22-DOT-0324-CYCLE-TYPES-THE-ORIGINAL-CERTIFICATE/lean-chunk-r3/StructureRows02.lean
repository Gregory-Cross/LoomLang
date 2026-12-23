import CertificateEdges
namespace StructureRows02
open CertificateCore
def phases : List Nat := [2,2,3,3,4,4,2,3,3,4,4,2,3,3,4,4,4,4,4,4,4,4,4,2,3,4,4,4,2,3,4,4,4,3,4,4,4]
def allowed (p : Nat) : List Nat := if p == 2 then [0,1,2,3,4,5,6] else if p == 3 then [2,3,4,5,6] else [3,4,5,6,7]
def after (o : Nat) : Nat := if o == 0 then 2 else if o == 1 || o == 2 then 3 else 4
theorem row_12 : (([(2,2),(3,30),(4,4),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,30),(4,4),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_12
theorem row_13 : (([(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_13
theorem row_14 : (([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_14
theorem row_15 : (([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_15
theorem row_16 : (([(3,31),(4,4),(5,5),(6,4),(7,32)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,31),(4,4),(5,5),(6,4),(7,32)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_16
theorem row_17 : (([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_17

end StructureRows02
