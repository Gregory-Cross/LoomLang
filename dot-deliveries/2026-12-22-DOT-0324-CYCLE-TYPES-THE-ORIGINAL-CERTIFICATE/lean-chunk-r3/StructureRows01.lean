import CertificateEdges
namespace StructureRows01
open CertificateCore
def phases : List Nat := [2,2,3,3,4,4,2,3,3,4,4,2,3,3,4,4,4,4,4,4,4,4,4,2,3,4,4,4,2,3,4,4,4,3,4,4,4]
def allowed (p : Nat) : List Nat := if p == 2 then [0,1,2,3,4,5,6] else if p == 3 then [2,3,4,5,6] else [3,4,5,6,7]
def after (o : Nat) : Nat := if o == 0 then 2 else if o == 1 || o == 2 then 3 else 4
theorem row_6 : (([(0,23),(1,24),(2,3),(3,25),(4,10),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,23),(1,24),(2,3),(3,25),(4,10),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_6
theorem row_7 : (([(2,2),(3,26),(4,4),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,26),(4,4),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_7
theorem row_8 : (([(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_8
theorem row_9 : (([(3,27),(4,10),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,27),(4,10),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_9
theorem row_10 : (([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_10
theorem row_11 : (([(0,28),(1,29),(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,28),(1,29),(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_11

end StructureRows01
