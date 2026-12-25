import BestPrices24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
theorem main_best_g_bad (A:List (List (Bool×Nat)))(R:List Nat)(n:Nat)(G y x:List (Bool×Nat))(K D:Nat)
 (h:R.length=A.length)(hg:G.length≠n+1)(p:Pair)
 (hw:Call program 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p):
 Call program 12 [mainEnv A R n (bestOffer G K y x D)] (truthV false) (bestGoalBad A.length n G.length p):=by
 let o:=extendO NoCalls 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p
 have ho:=extendO_ok noCalls_ok hw
 refine ⟨mainDef,mainBody,rfl,rfl,eval_sound ho _ 170 _ _ _ ?_⟩
 by_cases hlt:G.length<n+1 <;>
  simp [eval,args,mainBody,mainEnv,bestOffer,signedRows,signedList,relList,lengthEvent,getEvent,primEvent,analyse,findArm,orderOf,order,truthV,h,hg,hlt,o,extendO_hit,bestGoalBad,bestBaseOps,frontOps,pickCost,lenCost] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega
theorem main_best_y_bad (A:List (List (Bool×Nat)))(R:List Nat)(n:Nat)(G y x:List (Bool×Nat))(K D:Nat)
 (h:R.length=A.length)(hg:G.length=n+1)(hy:y.length≠A.length)(p:Pair)
 (hw:Call program 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p):
 Call program 12 [mainEnv A R n (bestOffer G K y x D)] (truthV false) (bestYBad A.length n y.length p):=by
 let o:=extendO NoCalls 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p
 have ho:=extendO_ok noCalls_ok hw
 refine ⟨mainDef,mainBody,rfl,rfl,eval_sound ho _ 170 _ _ _ ?_⟩
 by_cases hlt:y.length<A.length <;>
  simp [eval,args,mainBody,mainEnv,bestOffer,signedRows,signedList,relList,lengthEvent,getEvent,primEvent,analyse,findArm,orderOf,order,truthV,h,hg,hy,hlt,o,extendO_hit,bestYBad,bestBaseOps,frontOps,pickCost,lenCost] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega
#print axioms main_best_g_bad
#print axioms main_best_y_bad
end LoomE4.Inequalities
