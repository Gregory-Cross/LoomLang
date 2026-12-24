import Allowance13_646
namespace LoomE3.Code646
#eval grant13 3 1 3
#eval grant13 3 1 4
#eval grant13 3 2 1
#eval grant13 3 2 2
#eval grant13 3 3 1
#eval grant13 3 3 2
#eval grant13 4 4 1
#eval grant13 4 4 2
#eval grant13 5 5 1
#eval grant13 5 5 2
#eval grant13 0 0 0
example : Right13 0 0 [] [[]] [] [] := by simp [Right13]
example : Right13 2 1 [[1,0]] [[0,0],[1,0]] [1] [1,0] := by simp [Right13] <;> decide
-- Same rectangular shape despite false evidence (coefficient and submitted word disagree).
example : Right13 2 1 [[1,0]] [[0,0],[1,0]] [0] [1,0] := by simp [Right13] <;> decide
example : ¬ Right13 2 1 [[1,0]] [[0,0]] [0] [1,0] := by simp [Right13]
example : ¬ Right13 2 1 [[2,0]] [[0,0],[1,0]] [0] [1,0] := by simp [Right13]
end LoomE3.Code646
