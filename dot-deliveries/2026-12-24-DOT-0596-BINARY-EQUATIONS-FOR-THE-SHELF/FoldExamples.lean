import FoldMain
namespace LoomE4.Rows596
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000
/-- Concrete x=1 satisfies one equation x=1. -/
theorem exampleSat : ∃ p, Returns program (question 1 [3] 0 1) yesSat p :=
  ⟨_,returns_of_computed (n:=2000) (k:=⟨10000,10000⟩) rfl⟩
/-- Two contradictory rows x=0 and x=1; XOR of both augmented
rows is 2, a zero coefficient and nonzero RHS. -/
theorem exampleUnsat : ∃ p, Returns program (question 1 [1,3] 1 3) yesUnsat p :=
  ⟨_,returns_of_computed (n:=2000) (k:=⟨10000,10000⟩) rfl⟩
theorem exampleSat_math : RowsMath.Solves 1 [3] 1 := by
  refine ⟨by decide,?_⟩
  intro r hr
  simp at hr
  subst r
  decide
theorem exampleUnsat_math : RowsMath.Inconsistent 1 [1,3] :=
  RowsMath.contradiction_sound 1 [1,3] 3 (by decide)
theorem exampleFold : program.value 4 [.nat 5,.nat 1,.nat 21] = some (.nat 1) := by
  rw [parity_exact 5 21 (by decide)]
  rfl
theorem exampleZero : program.value 4 [.nat 0,.nat 1,.nat 0] = some (.nat 0) := by
  rw [parity_exact 0 0 (by decide)]
  rfl
#print axioms exampleFold
#print axioms exampleZero
#print axioms exampleSat
#print axioms exampleUnsat
#print axioms exampleSat_math
#print axioms exampleUnsat_math
end LoomE4.Rows596
