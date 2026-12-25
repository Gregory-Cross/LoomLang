import RefutesBudget24
import Cancel24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
theorem refutes_none_full24 (A:List (List (Bool×Nat)))(R:List Nat)(y:List (Bool×Nat))(n H b:Nat)
 (hR:R.length=A.length)(hy:y.length=A.length)(hrt:∀ r∈R,r<3)
 (hshape:∀ row∈A,row.length=n+1)(hA:∀ row∈A,∀ z∈row,bits z.2≤b)(hyb:∀ v∈y,bits v.2≤b)
 (h3:3≤H)(hb:1≤b)(hH:2*b+bits (max A.length n+1)≤H):
 ∃ flag p,Call program 9 (refutesEnv A R y n Value.none 1) (truthV flag) p ∧ p≤refutesCap H b A.length n false:=by
 have hn:bits n≤H:=Nat.le_trans (bits_mono (by omega : n≤max A.length n+1)) (by omega)
 have hcol:=column_none24 A y n H b (by omega) (by intro r hr;have:=hshape r hr;omega) h3 hb hH hA hyb
 have hcan:=cancel_budget24 A y Value.none n n H b false (by omega) h3 hn hcol
 have hf:1<2^(2*b):=by
   have ht:=Nat.pow_le_pow_right (by decide:0<2) (show 2≤2*b by omega)
   omega
 exact refutes_budget24 A R y n H b Value.none 1 false hR hy hrt hyb h3 hb hH hf (hcol n (by omega)) hcan

theorem refutes_goal_full24 (A:List (List (Bool×Nat)))(R:List Nat)(y G:List (Bool×Nat))(K n H b:Nat)
 (hR:R.length=A.length)(hy:y.length=A.length)(hrt:∀ r∈R,r<3)
 (hshape:∀ row∈A,row.length=n+1)(hg:G.length=n+1)
 (hA:∀ row∈A,∀ z∈row,bits z.2≤b)(hyb:∀ v∈y,bits v.2≤b)(hG:∀ v∈G,bits v.2≤b)(hK:bits K≤b)
 (h3:3≤H)(hb:1≤b)(hH:2*b+bits (max A.length n+1)≤H):
 ∃ flag p,Call program 9 (refutesEnv A R y n (goalV G K) (K+1)) (truthV flag) p ∧ p≤refutesCap H b A.length n true:=by
 have hn:bits n≤H:=Nat.le_trans (bits_mono (by omega : n≤max A.length n+1)) (by omega)
 have hcol:=column_goal24 A y G K n H b (by omega) (by intro r hr;have:=hshape r hr;omega) (by omega) h3 hb hH hA hyb hG hK
 have hcan:=cancel_budget24 A y (goalV G K) n n H b true (by omega) h3 hn hcol
 have hf:K+1<2^(2*b):=by
   have ht:=Nat.pow_lt_pow_right (by decide:1<2) (show b<2*b by omega)
   have hk:K<2^b:=(lt_two_pow_iff_bits_le hb).2 hK
   omega
 exact refutes_budget24 A R y n H b (goalV G K) (K+1) true hR hy hrt hyb h3 hb hH hf (hcol n (by omega)) hcan
#print axioms refutes_none_full24
#print axioms refutes_goal_full24
end LoomE4.Inequalities
