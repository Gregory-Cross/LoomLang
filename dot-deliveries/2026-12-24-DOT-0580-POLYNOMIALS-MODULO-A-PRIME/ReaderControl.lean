import Join
namespace LoomE3.Poly12.ReaderControl
open IntList PolyMath
/-- The reader's stronger separating example: the integer polynomial really is a square. -/
example : mulP [1,1,1] [1,1,1]=[1,2,3,2,1] := by decide
def correct : List (Nat×List (List Nat)) :=
  [(2,[[1,1,1],[1,1,1]]),(3,[[2,1],[2,1],[2,1],[2,1]])]
def collapsed : List (Nat×List (List Nat)) :=
  [(2,[[1,1,1]]),(3,[[2,1]])]
example : allDegree correct 1=false ∧ allDegree correct 2=true := by decide
example : allDegree collapsed 1=false ∧ allDegree collapsed 2=false := by decide
example : excludeDegree correct 4 1=false := by rw [excludeDegree]; rw [excludeDegree]; decide
example : excludeDegree collapsed 4 1=true := by rw [excludeDegree]; rw [excludeDegree]; rw [excludeDegree]; decide

-- The actual source subset helper returns the crucial degree-2 bit.
open Generated
example : program.value 46 [rl correct,.nat 2]=some (.nat 1) := by rw [allVal]; rfl
example : program.value 46 [rl collapsed,.nat 2]=some (.nat 0) := by rw [allVal]; rfl
end LoomE3.Poly12.ReaderControl
