import Leaves24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000

def signedList (xs:List (Bool×Nat)):Value:=.tuple (xs.map (fun z=>sV z.1 z.2))
def signedRows (rs:List (List (Bool×Nat))):Value:=.tuple (rs.map signedList)
def goalV (G:List (Bool×Nat)) (K:Nat):Value:=.case option 1 (.tuple [signedList G,.nat K])
def pickCost (i:Nat):Pair:=⟨bits i+2,0⟩
def noGoalPrice :Pair:=⟨3,0⟩+(tupleQuote [.nat 0,.nat 0]).price
def goalPrice (i:Nat) (p:Pair):Pair:=⟨7,0⟩+pickCost 0+pickCost i+pickCost 1+p

theorem start_none (i:Nat):
 Call program 7 [Value.none,.nat i] (pairV 0 0) noGoalPrice:=by
 refine ⟨startDef,startBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 rfl
theorem start_none_cap (i H b:Nat) (hH:3≤H):
 ∃ p, Call program 7 [Value.none,.nat i] (pairV 0 0) p ∧ p≤startCap H b false:=by
 refine ⟨noGoalPrice,start_none i,?_⟩
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have ht:=tuple2_cap (x:=.nat 0) (y:=.nat 0) h0 h0
 simp [startCap,startBill,bill,noGoalPrice,qGet,qLen,qTuple,qCase,qAdd,qSub,qCmp,qMul,Pair.le_def,Pair.add_W,Pair.add_C] at *
 omega

theorem start_goal (G:List (Bool×Nat)) (K i:Nat) (hi:i<G.length):
 Call program 7 [goalV G K,.nat i] (minusOut G[i].1 G[i].2 K) (goalPrice i (minusPrice G[i].1 G[i].2 K)):=by
 let o:=extendO NoCalls 0 [sV G[i].1 G[i].2,.nat K] (minusOut G[i].1 G[i].2 K) (minusPrice G[i].1 G[i].2 K)
 have ho:=extendO_ok noCalls_ok (minus_exact G[i].1 G[i].2 K)
 have hg:(G.map (fun z=>sV z.1 z.2))[i]?=some (sV G[i].1 G[i].2):=by rw [List.getElem?_map,(List.getElem?_eq_some_getElem_iff hi).2 trivial];rfl
 refine ⟨startDef,startBody,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [eval,args,goalV,startBody,analyse,findArm,signedList,option,getEvent,hg,o,extendO_hit,goalPrice,pickCost]
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega

theorem start_goal_cap (G:List (Bool×Nat)) (K i H b:Nat) (hi:i<G.length) (hiB:bits i≤H)
 (hG:∀ g∈G,bits g.2≤b) (hK:bits K≤b) (hH:3≤H) (hbH:2*b≤H):
 ∃ u v p, Call program 7 [goalV G K,.nat i] (pairV u v) p ∧ u+v=G[i].2*K ∧ p≤startCap H b true:=by
 have hb:=hG G[i] (List.getElem_mem hi)
 have hmc:=minus_budget G[i].1 G[i].2 K H b hb hK hH hbH
 have hc:=start_goal G K i hi
 let p:=goalPrice i (minusPrice G[i].1 G[i].2 K)
 have hp:p≤startCap H b true:=by
  have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
  have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) hH
  simp [p,goalPrice,pickCost,startCap,startBill,bill,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul,Pair.add_W,Pair.add_C] at *
  omega
 cases hsign:G[i].1 with
 | false=>exact ⟨0,G[i].2*K,p,by simpa [p,minusOut,hsign] using hc,by simp,hp⟩
 | true=>exact ⟨G[i].2*K,0,p,by simpa [p,minusOut,hsign] using hc,by simp,hp⟩
#print axioms start_none_cap
#print axioms start_goal_cap
end LoomE4.Inequalities
