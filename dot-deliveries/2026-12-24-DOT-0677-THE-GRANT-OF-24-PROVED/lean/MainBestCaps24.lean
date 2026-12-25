import BestPrices24
namespace LoomE4.Inequalities
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

theorem main_best_cap (m n K H b:Nat)(G:Value)(p q r s:Pair)(pf rf:Bool)(h3:3≤H)(hm:bits m≤H)
 (hn:bits (n+1)≤H)(hK:bits K≤H)(hK1:bits (1+K)≤H)(hG:G.h≤H):
 bestMainPrice m n K G pf rf p q r s≤mainBill H b 2+p+q+r+s:=by
 have h4:bits 4≤H:=Nat.le_trans (by decide:bits 4≤3) h3
 have h5:bits 5≤H:=Nat.le_trans (by decide:bits 5≤3) h3
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) h3
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) h3
 have h2:bits 2≤H:=Nat.le_trans (by decide:bits 2≤3) h3
 have h33:bits 3≤H:=Nat.le_trans (by decide:bits 3≤3) h3
 have hn0:=Nat.le_trans (bits_mono (Nat.le_succ n)) hn
 have hc:=cmp_cap h4 h4
 have hc5:=cmp_cap h5 h5
 have hcr:=cmp_cap hm hm
 have hcg:=cmp_cap hn hn
 have ha:=add_cap hn0 h1 hn
 have hak:=add_cap h1 hK hK1
 have ht:=tuple2_cap (x:=G) (y:=.nat K) hG hK
 cases pf <;>cases rf <;>
  simp [bestMainPrice,bestBefore,bestBaseOps,frontOps,pickCost,lenCost,bill,mainBill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at * <;> omega

theorem main_best_g_bad_cap (m n g H b:Nat)(p:Pair)(h3:3≤H)(hm:bits m≤H)(hn:bits (n+1)≤H)(hg:bits g≤H):
 bestGoalBad m n g p≤mainBill H b 2+p:=by
 have h4:bits 4≤H:=Nat.le_trans (by decide:bits 4≤3) h3
 have h5:bits 5≤H:=Nat.le_trans (by decide:bits 5≤3) h3
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) h3
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) h3
 have h2:bits 2≤H:=Nat.le_trans (by decide:bits 2≤3) h3
 have h33:bits 3≤H:=Nat.le_trans (by decide:bits 3≤3) h3
 have hn0:=Nat.le_trans (bits_mono (Nat.le_succ n)) hn
 have hc:=cmp_cap h4 h4
 have hc5:=cmp_cap h5 h5
 have hcr:=cmp_cap hm hm
 have hcg:=cmp_cap hg hn
 have ha:=add_cap hn0 h1 hn
 simp [bestGoalBad,bestBaseOps,frontOps,pickCost,lenCost,bill,mainBill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at *;omega

theorem main_best_y_bad_cap (m n y H b:Nat)(p:Pair)(h3:3≤H)(hm:bits m≤H)(hn:bits (n+1)≤H)(hy:bits y≤H):
 bestYBad m n y p≤mainBill H b 2+p:=by
 have h4:bits 4≤H:=Nat.le_trans (by decide:bits 4≤3) h3
 have h5:bits 5≤H:=Nat.le_trans (by decide:bits 5≤3) h3
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) h3
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) h3
 have h2:bits 2≤H:=Nat.le_trans (by decide:bits 2≤3) h3
 have h33:bits 3≤H:=Nat.le_trans (by decide:bits 3≤3) h3
 have hn0:=Nat.le_trans (bits_mono (Nat.le_succ n)) hn
 have hc:=cmp_cap h4 h4
 have hc5:=cmp_cap h5 h5
 have hcr:=cmp_cap hm hm
 have hcg:=cmp_cap hn hn
 have hcy:=cmp_cap hy hm
 have ha:=add_cap hn0 h1 hn
 simp [bestYBad,bestBaseOps,frontOps,pickCost,lenCost,bill,mainBill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at *;omega
#print axioms main_best_cap
end LoomE4.Inequalities
