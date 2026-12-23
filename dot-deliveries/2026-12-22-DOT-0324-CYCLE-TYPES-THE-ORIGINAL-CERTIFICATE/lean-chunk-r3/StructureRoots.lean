import CertificateEdges
namespace StructureRoots
open CertificateCore
def phases : List Nat := [2,2,3,3,4,4,2,3,3,4,4,2,3,3,4,4,4,4,4,4,4,4,4,2,3,4,4,4,2,3,4,4,4,3,4,4,4]
def roots : List (Nat × Nat × Nat) := [(0,0,2),(1,1,2),(2,2,3),(3,3,3),(4,4,4),(5,5,4),(6,4,4),(7,5,4)]
theorem exactPhases : phases.length = 37 := by decide
#print axioms exactPhases
theorem rootCount : roots.map (fun r => r.1) = [0,1,2,3,4,5,6,7] := by decide
#print axioms rootCount
theorem rootPhases : roots.all (fun (_,r,p) => r < 37 && phases[r]?.getD 0 == p) = true := by decide
#print axioms rootPhases
end StructureRoots
