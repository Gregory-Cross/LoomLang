import CertificateEdges
namespace StructureRows05
open CertificateCore
def phases : List Nat := [2,2,3,3,4,4,2,3,3,4,4,2,3,3,4,4,4,4,4,4,4,4,4,2,3,4,4,4,2,3,4,4,4,3,4,4,4]
def allowed (p : Nat) : List Nat := if p == 2 then [0,1,2,3,4,5,6] else if p == 3 then [2,3,4,5,6] else [3,4,5,6,7]
def after (o : Nat) : Nat := if o == 0 then 2 else if o == 1 || o == 2 then 3 else 4
theorem row_30 : (([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_30
theorem row_31 : (([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_31
theorem row_32 : (([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_32
theorem row_33 : (([(2,2),(3,10),(4,4),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,10),(4,4),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_33
theorem row_34 : (([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_34
theorem row_35 : (([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_35

end StructureRows05
