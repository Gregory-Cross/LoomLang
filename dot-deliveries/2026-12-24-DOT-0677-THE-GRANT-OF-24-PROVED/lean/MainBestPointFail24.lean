import BestPrices24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
theorem main_best_point_fail (A:List (List (Bool×Nat)))(R:List Nat)(n:Nat)(G y x:List (Bool×Nat))(K D:Nat)
 (h:R.length=A.length)(hy:y.length=A.length)(hg:G.length=n+1)
 (p q:Pair)
 (hw:Call program 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p)
 (hp:Call program 11 (pointEnv A R x n D A.length) (truthV false) q):
 Call program 12 [mainEnv A R n (bestOffer G K y x D)] (truthV false) (bestMainPrice A.length n K (signedList G) false false p q ⟨0,0⟩ ⟨0,0⟩):=by
 let a:=extendO NoCalls 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p
 let o:=extendO a 11 (pointEnv A R x n D A.length) (truthV false) q
 have ho:=extendO_ok (extendO_ok noCalls_ok hw) hp
 refine ⟨mainDef,mainBody,rfl,rfl,eval_sound ho _ 170 _ _ _ ?_⟩
 simp [eval,args,mainBody,mainEnv,bestOffer,shownV,pointEnv,signedRows,signedList,relList,lengthEvent,getEvent,primEvent,analyse,findArm,orderOf,order,rV,truthV,h,hy,hg,a,o,extendO_miss,extendO_hit,bestMainPrice,bestBefore,bestBaseOps,frontOps,pickCost,lenCost]
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Value.h,localQuote,literalQuote,callQuote,caseQuote,Quote.price,Quote.known] <;> omega
#print axioms main_best_point_fail
end LoomE4.Inequalities
