import WholeNone24
import RefutesFull24
namespace LoomE4.Inequalities
open ExactBody668
theorem whole_none24 (A:List (List (Bool×Nat)))(R:List Nat)(y:List (Bool×Nat))(n H b:Nat)
 (hrt:∀ r∈R,r<3)(hA:∀ row∈A,∀ z∈row,bits z.2≤b)(hyb:∀ v∈y,bits v.2≤b)
 (h3:3≤H)(hb:1≤b)(hH:2*b+bits (max A.length n+1)≤H)
 (hRlen:bits R.length≤H)(hYlen:bits y.length≤H)
 (hcols:∀ r∈A,bits r.length≤H):
 ∃ v p, Returns program (mainEnv A R n (noneOffer y)) v p ∧ p≤wholeCap H b A.length n 1:=by
 apply whole_none_join24 A R y n H b h3 hb hH hRlen hYlen hcols
 intro hR hy hshape
 exact refutes_none_full24 A R y n H b hR hy hrt hshape hA hyb h3 hb hH
#print axioms whole_none24
end LoomE4.Inequalities
