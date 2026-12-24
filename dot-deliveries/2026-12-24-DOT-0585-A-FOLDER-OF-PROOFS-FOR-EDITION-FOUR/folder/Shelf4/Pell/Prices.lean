import Shelf4.Pell.Acceptance
namespace LoomE4.Pell576
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
theorem price2 : Returns program (inputV 2 1 3 2 [(1,1,2)]) yes ⟨2355,140⟩ := by
  apply returns_of_computed (n:=10000) (k:=⟨2355,140⟩)
  rfl
theorem price3 : Returns program (inputV 3 1 2 1 [(1,2,1),(1,1,2)]) yes ⟨3220,197⟩ := by
  apply returns_of_computed (n:=10000) (k:=⟨3220,197⟩)
  rfl
theorem price13 : Returns program (inputV 13 3 649 180 [(3,4,1),(1,3,1),(2,3,1),(1,4,1),(3,1,6)]) yes ⟨8018,539⟩ := by
  apply returns_of_computed (n:=10000) (k:=⟨8018,539⟩)
  rfl
theorem refusesSecond : Returns program (inputV 2 1 17 12 [(1,1,2)]) no ⟨2311,136⟩ := by
  apply returns_of_computed (n:=10000) (k:=⟨2311,136⟩)
  rfl
#print axioms refusesSecond
#print axioms price2
#print axioms price3
#print axioms price13
end LoomE4.Pell576
