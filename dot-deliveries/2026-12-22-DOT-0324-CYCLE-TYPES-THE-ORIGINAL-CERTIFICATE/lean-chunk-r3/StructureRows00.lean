import CertificateEdges
namespace StructureRows00
open CertificateCore
def phases : List Nat := [2,2,3,3,4,4,2,3,3,4,4,2,3,3,4,4,4,4,4,4,4,4,4,2,3,4,4,4,2,3,4,4,4,3,4,4,4]
def allowed (p : Nat) : List Nat := if p == 2 then [0,1,2,3,4,5,6] else if p == 3 then [2,3,4,5,6] else [3,4,5,6,7]
def after (o : Nat) : Nat := if o == 0 then 2 else if o == 1 || o == 2 then 3 else 4
theorem row_0 : (([(0,6),(1,7),(2,8),(3,9),(4,10),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,6),(1,7),(2,8),(3,9),(4,10),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_0
theorem row_1 : (([(0,11),(1,12),(2,13),(3,14),(4,15),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,11),(1,12),(2,13),(3,14),(4,15),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_1
theorem row_2 : (([(2,2),(3,16),(4,17),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,16),(4,17),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_2
theorem row_3 : (([(2,3),(3,18),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,3),(3,18),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_3
theorem row_4 : (([(3,19),(4,5),(5,4),(6,5),(7,20)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,19),(4,5),(5,4),(6,5),(7,20)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_4
theorem row_5 : (([(3,21),(4,4),(5,5),(6,4),(7,22)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,21),(4,4),(5,5),(6,4),(7,22)] : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide
#print axioms row_5

end StructureRows00
