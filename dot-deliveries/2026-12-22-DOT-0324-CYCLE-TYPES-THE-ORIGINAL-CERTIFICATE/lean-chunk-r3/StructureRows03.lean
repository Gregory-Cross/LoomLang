import CertificateEdges
namespace StructureRows03
open CertificateCore
def phases : List Nat := [2,2,3,3,4,4,2,3,3,4,4,2,3,3,4,4,4,4,4,4,4,4,4,2,3,4,4,4,2,3,4,4,4,3,4,4,4]
def allowed (p : Nat) : List Nat := if p == 2 then [0,1,2,3,4,5,6] else if p == 3 then [2,3,4,5,6] else [3,4,5,6,7]
def after (o : Nat) : Nat := if o == 0 then 2 else if o == 1 || o == 2 then 3 else 4
theorem row_18 : (([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_18
theorem row_19 : (([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_19
theorem row_20 : (([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_20
theorem row_21 : (([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_21
theorem row_22 : (([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_22
theorem row_23 : (([(0,0),(1,33),(2,3),(3,34),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,0),(1,33),(2,3),(3,34),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_23

end StructureRows03
