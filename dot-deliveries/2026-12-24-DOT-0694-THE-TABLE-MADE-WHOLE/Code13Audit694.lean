import Shelf.Code.Price.Allowance
namespace LoomE3.CodeAllowance
theorem shelf13_grant694 : allowance 3 1 3 = ⟨9480,520⟩ := by decide
theorem reader13_grant694 : allowance 2 1 1 = ⟨7584,416⟩ := by decide
theorem shelf13_formed694 : Formed 3 1 [[1,1,1]] [[0,0,0],[1,1,1]] [1] [1,1,1] := by simp [Formed]
end LoomE3.CodeAllowance
#print axioms LoomE3.CodeAllowance.enough
#print axioms LoomE3.CodeAllowance.sharp_enough
#print axioms LoomE3.CodeAllowance.shelf13_grant694
#print axioms LoomE3.CodeAllowance.reader13_grant694
#print axioms LoomE3.CodeAllowance.shelf13_formed694
