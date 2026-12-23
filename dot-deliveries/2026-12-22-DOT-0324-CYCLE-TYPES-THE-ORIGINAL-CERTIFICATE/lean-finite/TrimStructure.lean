import CertificateEdges
namespace TrimStructure
open CertificateCore
def states : List (List Triple) := [[(0,-3,6),(0,-2,4),(0,-1,2),(0,0,0),(0,1,-2),(0,2,-4),(0,3,-6)],[(-2,-1,4),(-2,0,0),(0,-2,4),(0,-1,0),(0,0,-4),(0,1,-8),(2,1,0)],[(1,-1,3),(1,0,0),(1,0,2),(1,1,-1)],[(0,-1,0),(0,-1,2),(0,0,0),(0,1,0)],[(0,0,0),(0,1,0),(2,0,0)],[(-1,-1,1),(-1,0,0),(1,0,0)],[(0,-2,8),(0,-1,2),(0,0,-4),(0,0,4),(0,1,2),(0,2,-4),(2,-1,2),(2,0,0)],[(-1,-1,1),(-1,0,0),(-1,1,-3),(1,-1,-1)],[(0,-2,0),(0,-1,0),(0,0,0),(2,0,0)],[(0,-1,0),(0,0,0),(0,1,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(-4,0,0),(0,-3,0),(0,-2,12),(0,-1,-2),(0,0,-4),(0,0,2),(0,2,-4),(2,-1,0),(2,2,-4)],[(-3,0,0),(-1,-1,-1),(-1,0,0),(1,1,-1)],[(0,-2,0),(0,-1,0),(0,0,0),(2,0,0)],[(-2,0,0),(0,0,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(0,-1,0),(0,0,0),(0,1,0)],[(0,-1,0),(0,0,0),(0,1,0)],[(0,-1,0),(0,0,0),(0,1,0)],[(0,-1,0),(0,0,0),(0,1,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(-2,1,-2),(0,-2,0),(0,-1,-2),(0,-1,0),(0,-1,6),(0,0,0),(0,1,2),(0,2,0)],[(-1,-1,1),(-1,0,0),(1,0,0)],[(0,-1,0),(0,0,0),(0,1,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(0,-1,0),(0,0,0),(0,1,0)],[(0,-1,-2),(0,0,0),(0,1,-2),(0,1,0),(0,2,4),(2,0,0),(4,0,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(0,-1,0),(0,0,0),(0,1,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)],[(-1,-1,-1),(-1,0,0),(1,0,0)]]
def phases : List Nat := [2,2,3,3,4,4,2,3,3,4,4,2,3,3,4,4,4,4,4,4,4,4,4,2,3,4,4,4,2,3,4,4,4,3,4,4,4]
def edges : List (Nat × Nat × Nat) := [(0,0,6),(0,1,7),(0,2,8),(0,3,9),(0,4,10),(0,5,4),(0,6,5),(1,0,11),(1,1,12),(1,2,13),(1,3,14),(1,4,15),(1,5,4),(1,6,5),(2,2,2),(2,3,16),(2,4,17),(2,5,5),(2,6,4),(3,2,3),(3,3,18),(3,4,5),(3,5,4),(3,6,5),(4,3,19),(4,4,5),(4,5,4),(4,6,5),(4,7,20),(5,3,21),(5,4,4),(5,5,5),(5,6,4),(5,7,22),(6,0,23),(6,1,24),(6,2,3),(6,3,25),(6,4,10),(6,5,4),(6,6,5),(7,2,2),(7,3,26),(7,4,4),(7,5,5),(7,6,4),(8,2,3),(8,3,4),(8,4,5),(8,5,4),(8,6,5),(9,3,27),(9,4,10),(9,5,4),(9,6,5),(9,7,9),(10,3,16),(10,4,4),(10,5,5),(10,6,4),(10,7,16),(11,0,28),(11,1,29),(11,2,3),(11,3,4),(11,4,5),(11,5,4),(11,6,5),(12,2,2),(12,3,30),(12,4,4),(12,5,5),(12,6,4),(13,2,3),(13,3,4),(13,4,5),(13,5,4),(13,6,5),(14,3,9),(14,4,5),(14,5,4),(14,6,5),(14,7,9),(15,3,10),(15,4,4),(15,5,5),(15,6,4),(15,7,10),(16,3,31),(16,4,4),(16,5,5),(16,6,4),(16,7,32),(17,3,9),(17,4,5),(17,5,4),(17,6,5),(17,7,9),(18,3,9),(18,4,5),(18,5,4),(18,6,5),(18,7,9),(19,3,9),(19,4,5),(19,5,4),(19,6,5),(19,7,9),(20,3,9),(20,4,5),(20,5,4),(20,6,5),(20,7,9),(21,3,16),(21,4,4),(21,5,5),(21,6,4),(21,7,16),(22,3,16),(22,4,4),(22,5,5),(22,6,4),(22,7,16),(23,0,0),(23,1,33),(23,2,3),(23,3,34),(23,4,5),(23,5,4),(23,6,5),(24,2,2),(24,3,35),(24,4,4),(24,5,5),(24,6,4),(25,3,9),(25,4,5),(25,5,4),(25,6,5),(25,7,9),(26,3,26),(26,4,4),(26,5,5),(26,6,4),(26,7,36),(27,3,9),(27,4,10),(27,5,4),(27,6,5),(27,7,9),(28,0,0),(28,1,2),(28,2,3),(28,3,4),(28,4,5),(28,5,4),(28,6,5),(29,2,2),(29,3,10),(29,4,4),(29,5,5),(29,6,4),(30,3,10),(30,4,4),(30,5,5),(30,6,4),(30,7,10),(31,3,16),(31,4,4),(31,5,5),(31,6,4),(31,7,16),(32,3,16),(32,4,4),(32,5,5),(32,6,4),(32,7,16),(33,2,2),(33,3,10),(33,4,4),(33,5,5),(33,6,4),(34,3,9),(34,4,5),(34,5,4),(34,6,5),(34,7,9),(35,3,10),(35,4,4),(35,5,5),(35,6,4),(35,7,10),(36,3,10),(36,4,4),(36,5,5),(36,6,4),(36,7,10)]
def roots : List (Nat × Nat × Nat) := [(0,0,2),(1,1,2),(2,2,3),(3,3,3),(4,4,4),(5,5,4),(6,4,4),(7,5,4)]
def allowed (p : Nat) : List Nat := if p == 2 then [0,1,2,3,4,5,6] else if p == 3 then [2,3,4,5,6] else [3,4,5,6,7]
def after (o : Nat) : Nat := if o == 0 then 2 else if o == 1 || o == 2 then 3 else 4
theorem everyRowGoal : states.all (fun s => s.any goal) = true := by decide
#print axioms everyRowGoal
theorem everyRootPhase : roots.all (fun (_,r,p) => r < states.length && phases[r]?.getD 0 == p) = true := by decide
#print axioms everyRootPhase
-- The direct root list covers the eight permitted starting kinds in T's order.
theorem rootCount : roots.map (fun r => r.1) = [0,1,2,3,4,5,6,7] := by decide
#print axioms rootCount
theorem row_0 : ([(0,6),(1,7),(2,8),(3,9),(4,10),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,6),(1,7),(2,8),(3,9),(4,10),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_0
theorem row_1 : ([(0,11),(1,12),(2,13),(3,14),(4,15),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,11),(1,12),(2,13),(3,14),(4,15),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_1
theorem row_2 : ([(2,2),(3,16),(4,17),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,16),(4,17),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_2
theorem row_3 : ([(2,3),(3,18),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,3),(3,18),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_3
theorem row_4 : ([(3,19),(4,5),(5,4),(6,5),(7,20)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,19),(4,5),(5,4),(6,5),(7,20)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_4
theorem row_5 : ([(3,21),(4,4),(5,5),(6,4),(7,22)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,21),(4,4),(5,5),(6,4),(7,22)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_5
theorem row_6 : ([(0,23),(1,24),(2,3),(3,25),(4,10),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,23),(1,24),(2,3),(3,25),(4,10),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_6
theorem row_7 : ([(2,2),(3,26),(4,4),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,26),(4,4),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_7
theorem row_8 : ([(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_8
theorem row_9 : ([(3,27),(4,10),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,27),(4,10),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_9
theorem row_10 : ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_10
theorem row_11 : ([(0,28),(1,29),(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,28),(1,29),(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_11
theorem row_12 : ([(2,2),(3,30),(4,4),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,30),(4,4),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_12
theorem row_13 : ([(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_13
theorem row_14 : ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_14
theorem row_15 : ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_15
theorem row_16 : ([(3,31),(4,4),(5,5),(6,4),(7,32)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,31),(4,4),(5,5),(6,4),(7,32)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_16
theorem row_17 : ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_17
theorem row_18 : ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_18
theorem row_19 : ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_19
theorem row_20 : ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_20
theorem row_21 : ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_21
theorem row_22 : ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_22
theorem row_23 : ([(0,0),(1,33),(2,3),(3,34),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,0),(1,33),(2,3),(3,34),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_23
theorem row_24 : ([(2,2),(3,35),(4,4),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,35),(4,4),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_24
theorem row_25 : ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_25
theorem row_26 : ([(3,26),(4,4),(5,5),(6,4),(7,36)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,26),(4,4),(5,5),(6,4),(7,36)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_26
theorem row_27 : ([(3,9),(4,10),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,10),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_27
theorem row_28 : ([(0,0),(1,2),(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).map Prod.fst == allowed 2 && ([(0,0),(1,2),(2,3),(3,4),(4,5),(5,4),(6,5)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_28
theorem row_29 : ([(2,2),(3,10),(4,4),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,10),(4,4),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_29
theorem row_30 : ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_30
theorem row_31 : ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_31
theorem row_32 : ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,16),(4,4),(5,5),(6,4),(7,16)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_32
theorem row_33 : ([(2,2),(3,10),(4,4),(5,5),(6,4)] : List (Nat × Nat)).map Prod.fst == allowed 3 && ([(2,2),(3,10),(4,4),(5,5),(6,4)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_33
theorem row_34 : ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,9),(4,5),(5,4),(6,5),(7,9)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_34
theorem row_35 : ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_35
theorem row_36 : ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).map Prod.fst == allowed 4 && ([(3,10),(4,4),(5,5),(6,4),(7,10)] : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide
#print axioms row_36
end TrimStructure
