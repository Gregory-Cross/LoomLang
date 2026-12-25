import MainNone24
namespace LoomE4.Inequalities
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

theorem main_none_cap (m n H b:Nat)(p q:Pair)(h3:3≤H)(hm:bits m≤H)(hn:bits (n+1)≤H):
 noneMainPrice m n p q≤mainBill H b 1+p+q:=by
 have h4:bits 4≤H:=Nat.le_trans (by decide:bits 4≤3) h3
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) h3
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) h3
 have h2:bits 2≤H:=Nat.le_trans (by decide:bits 2≤3) h3
 have h33:bits 3≤H:=Nat.le_trans (by decide:bits 3≤3) h3
 have hn0:=Nat.le_trans (bits_mono (Nat.le_succ n)) hn
 have hc:=cmp_cap h4 h4
 have hcr:=cmp_cap hm hm
 have ha:=add_cap hn0 h1 hn
 simp [noneMainPrice,frontOps,pickCost,lenCost,bill,mainBill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at *;omega
theorem main_none_bad_cap (m n l H b:Nat)(p:Pair)(h3:3≤H)(hm:bits m≤H)(hn:bits (n+1)≤H)(hl:bits l≤H):
 noneBadPrice m n l p≤mainBill H b 1+p:=by
 have h4:bits 4≤H:=Nat.le_trans (by decide:bits 4≤3) h3
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) h3
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) h3
 have h2:bits 2≤H:=Nat.le_trans (by decide:bits 2≤3) h3
 have h33:bits 3≤H:=Nat.le_trans (by decide:bits 3≤3) h3
 have hn0:=Nat.le_trans (bits_mono (Nat.le_succ n)) hn
 have hc:=cmp_cap h4 h4
 have hcr:=cmp_cap hm hm
 have hcy:=cmp_cap hl hm
 have ha:=add_cap hn0 h1 hn
 simp [noneBadPrice,frontOps,pickCost,lenCost,bill,mainBill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at *;omega

#print axioms main_none_cap
end LoomE4.Inequalities
