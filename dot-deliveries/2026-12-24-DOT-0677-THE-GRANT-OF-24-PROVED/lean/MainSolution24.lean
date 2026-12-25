import Point24
import Wide24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def mainEnv (A:List (List (Bool×Nat)))(R:List Nat)(n:Nat)(e:Value):Value:=
 .tuple [.nat n,signedRows A,relList R,e]
def solOffer (x:List (Bool×Nat))(d:Nat):Value:=.case ⟨"evidence",3⟩ 0 (.tuple [signedList x,.nat d])
def shownV (i:Nat)(good:Bool):Value:=if good then .case ⟨"system",3⟩ i (.tuple []) else truthV false
def frontOps (m r:Nat):Pair:=lenCost 4+(compareQuote 4 4).price+
 pickCost 0+pickCost 1+pickCost 2+pickCost 3+lenCost m+lenCost r+(compareQuote r m).price
def relFailPrice (m r:Nat):Pair:=⟨14,0⟩+frontOps m r
def rowFailPrice (m n:Nat)(p:Pair):Pair:=⟨19,0⟩+frontOps m m+(addQuote n 1).price+p
def solMainPrice (m n:Nat)(p q:Pair):Pair:=⟨31,0⟩+frontOps m m+(addQuote n 1).price+
 lenCost 2+(compareQuote 2 2).price+pickCost 0+pickCost 1+p+q

theorem main_rel_fail (A:List (List (Bool×Nat)))(R:List Nat)(n:Nat)(e:Value)(h:R.length≠A.length):
 Call program 12 [mainEnv A R n e] (truthV false) (relFailPrice A.length R.length):=by
 refine ⟨mainDef,mainBody,rfl,rfl,eval_sound noCalls_ok _ 150 _ _ _ ?_⟩
 by_cases hlt:R.length<A.length <;>
  simp [eval,args,mainBody,mainEnv,signedRows,relList,lengthEvent,getEvent,primEvent,analyse,findArm,orderOf,order,truthV,h,hlt,relFailPrice,frontOps,pickCost,lenCost] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega

theorem main_wide_fail (A:List (List (Bool×Nat)))(R:List Nat)(n:Nat)(e:Value)(h:R.length=A.length)(p:Pair)
 (hc:Call program 10 [signedRows A,.nat (n+1),.nat A.length] (truthV false) p):
 Call program 12 [mainEnv A R n e] (truthV false) (rowFailPrice A.length n p):=by
 let o:=extendO NoCalls 10 [signedRows A,.nat (n+1),.nat A.length] (truthV false) p
 have ho:=extendO_ok noCalls_ok hc
 refine ⟨mainDef,mainBody,rfl,rfl,eval_sound ho _ 150 _ _ _ ?_⟩
 simp [eval,args,mainBody,mainEnv,signedRows,relList,lengthEvent,getEvent,primEvent,analyse,findArm,orderOf,order,truthV,h,o,extendO_hit,rowFailPrice,frontOps,pickCost,lenCost]
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega

theorem main_solution (A:List (List (Bool×Nat)))(R:List Nat)(n:Nat)(x:List (Bool×Nat))(D:Nat)(h:R.length=A.length)
 (p q:Pair)(flag:Bool)
 (hc:Call program 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p)
 (hp:Call program 11 (pointEnv A R x n D A.length) (truthV flag) q):
 Call program 12 [mainEnv A R n (solOffer x D)] (shownV 0 flag) (solMainPrice A.length n p q):=by
 let a:=extendO NoCalls 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p
 let o:=extendO a 11 (pointEnv A R x n D A.length) (truthV flag) q
 have ho:=extendO_ok (extendO_ok noCalls_ok hc) hp
 refine ⟨mainDef,mainBody,rfl,rfl,eval_sound ho _ 150 _ _ _ ?_⟩
 cases flag <;>
  simp [eval,args,mainBody,mainEnv,solOffer,shownV,pointEnv,signedRows,relList,lengthEvent,getEvent,primEvent,analyse,findArm,orderOf,order,truthV,h,a,o,extendO_miss,extendO_hit,solMainPrice,frontOps,pickCost,lenCost] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega

theorem main_rel_cap (m r H b mode:Nat)(h3:3≤H)(hm:bits m≤H)(hr:bits r≤H):
 relFailPrice m r≤mainBill H b mode:=by
 have h4:bits 4≤H:=Nat.le_trans (by decide:bits 4≤3) h3
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) h3
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) h3
 have h2:bits 2≤H:=Nat.le_trans (by decide:bits 2≤3) h3
 have h33:bits 3≤H:=Nat.le_trans (by decide:bits 3≤3) h3
 have hc:=cmp_cap h4 h4
 have hcr:=cmp_cap hr hm
 by_cases hmode:mode=0 <;> by_cases hmode1:mode=1 <;> simp [mainBill,hmode,hmode1,relFailPrice,frontOps,pickCost,lenCost,bill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at * <;> omega

theorem main_row_cap (m n H b mode:Nat)(p:Pair)(h3:3≤H)(hm:bits m≤H)(hn:bits (n+1)≤H):
 rowFailPrice m n p≤mainBill H b mode+p:=by
 have h4:bits 4≤H:=Nat.le_trans (by decide:bits 4≤3) h3
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) h3
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) h3
 have h2:bits 2≤H:=Nat.le_trans (by decide:bits 2≤3) h3
 have h33:bits 3≤H:=Nat.le_trans (by decide:bits 3≤3) h3
 have hn0:=Nat.le_trans (bits_mono (Nat.le_succ n)) hn
 have hc:=cmp_cap h4 h4
 have hcr:=cmp_cap hm hm
 have ha:=add_cap hn0 h1 hn
 by_cases hmode:mode=0 <;> by_cases hmode1:mode=1 <;> simp [mainBill,hmode,hmode1,rowFailPrice,frontOps,pickCost,lenCost,bill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at * <;> omega

theorem main_sol_cap (m n H b:Nat)(p q:Pair)(h3:3≤H)(hm:bits m≤H)(hn:bits (n+1)≤H):
 solMainPrice m n p q≤mainBill H b 0+p+q:=by
 have h4:bits 4≤H:=Nat.le_trans (by decide:bits 4≤3) h3
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) h3
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) h3
 have h2:bits 2≤H:=Nat.le_trans (by decide:bits 2≤3) h3
 have h33:bits 3≤H:=Nat.le_trans (by decide:bits 3≤3) h3
 have hn0:=Nat.le_trans (bits_mono (Nat.le_succ n)) hn
 have hc:=cmp_cap h4 h4
 have hcr:=cmp_cap hm hm
 have hcp:=cmp_cap h2 h2
 have ha:=add_cap hn0 h1 hn
 simp [solMainPrice,frontOps,pickCost,lenCost,bill,mainBill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at * <;> omega

theorem call_returns (x v:Value)(p:Pair)(h:Call program 12 [x] v p):
 Returns program x v (entryQuote.price+p):=by
 obtain ⟨d,e,hd,he,hc⟩:=h
 exact program_returns_whole hd he hc
#print axioms call_returns
#print axioms main_solution
end LoomE4.Inequalities
