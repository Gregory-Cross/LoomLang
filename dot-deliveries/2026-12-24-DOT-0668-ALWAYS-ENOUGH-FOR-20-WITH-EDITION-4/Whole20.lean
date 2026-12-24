import WholeJoin20
import ValidRows668
namespace LoomE4.Ramsey668
open ExactBody668
/-- Every typed natural graph of exactly n rows, good or mathematically wrong,
has an exact ordinary return within the frozen E4 budget with no scheduled
interruption. Input-width premises express the maximum in FORMULA20.md,
not a correct-answer or valid-graph assumption. -/
theorem wholeBudget_typed (rows:List Nat)(n s t B:Nat)
 (hlen:rows.length=n)(hn:n+1≤B)(hbn:bits (n+1)≤B)(hB:3≤B)
 (hbs:bits s≤B)(hbt:bits t≤B)(hwidth:∀ r∈rows,bits r≤B):
 ∃ v p, Returns program (mainInput rows n s t) v p ∧ p≤wholeBudget B n s t := by
 have hbn':bits n≤B:=Nat.le_trans (bits_mono (Nat.le_succ n)) hbn
 exact wholeBudget_of_validation rows n s t B hlen hn hbn' hB hbs hbt
   (validRows_budget rows n B hlen hwidth hn hB)
#print axioms wholeBudget_typed
end LoomE4.Ramsey668
