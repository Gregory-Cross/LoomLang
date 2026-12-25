import Shelf4.Rows.Main
namespace LoomE4.ShelfRows
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000
/-- Concrete x=1 satisfies one equation x=1. -/
theorem exampleSat : ∃ p, Returns program (question 1 [3] 0 1) yesSat p :=
  ⟨_,returns_of_computed (n:=2000) (k:=⟨10000,10000⟩) rfl⟩
/-- Two contradictory rows x=0 and x=1; XOR of both augmented
rows is 2, a zero coefficient and nonzero RHS. -/
theorem exampleUnsat : ∃ p, Returns program (question 1 [1,3] 1 3) yesUnsat p :=
  ⟨_,returns_of_computed (n:=2000) (k:=⟨10000,10000⟩) rfl⟩
end LoomE4.ShelfRows
