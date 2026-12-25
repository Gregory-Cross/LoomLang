import Shelf4.Pell.Acceptance
/-
The two inputs of the shelf for program 10, computed by the kernel.
-/
namespace LoomE4.ShelfPell
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
theorem price2 : Returns program (inputV 2 1 3 2 [(1,1,2)]) yes ⟨2355,140⟩ := by
  apply returns_of_computed (n:=10000) (k:=⟨2355,140⟩)
  rfl
theorem refusesSecond : Returns program (inputV 2 1 17 12 [(1,1,2)]) no ⟨2311,136⟩ := by
  apply returns_of_computed (n:=10000) (k:=⟨2311,136⟩)
  rfl
end LoomE4.ShelfPell
