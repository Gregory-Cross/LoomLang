import MainSolution24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def noneOffer (y:List (Bool×Nat)):Value:=.case ⟨"evidence",3⟩ 1 (signedList y)
def bestOffer (G:List (Bool×Nat))(K:Nat)(y x:List (Bool×Nat))(D:Nat):Value:=
 .case ⟨"evidence",3⟩ 2 (.tuple [signedList G,.nat K,signedList y,signedList x,.nat D])
def refEnv (A:List (List (Bool×Nat)))(R:List Nat)(y:List (Bool×Nat))(n m:Nat)(g:Value)(F:Nat):List Value:=
 [signedRows A,relList R,signedList y,.nat n,.nat m,g,.nat F]
def noneMainPrice (m n:Nat)(p q:Pair):Pair:=⟨30,0⟩+frontOps m m+(addQuote n 1).price+lenCost m+(compareQuote m m).price+p+q
def noneBadPrice (m n l:Nat)(p:Pair):Pair:=⟨22,0⟩+frontOps m m+(addQuote n 1).price+lenCost l+(compareQuote l m).price+p

theorem main_none (A:List (List (Bool×Nat)))(R:List Nat)(n:Nat)(y:List (Bool×Nat))(h:R.length=A.length)(hy:y.length=A.length)
 (p q:Pair)(flag:Bool)
 (hc:Call program 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p)
 (hr:Call program 9 (refEnv A R y n A.length Value.none 1) (truthV flag) q):
 Call program 12 [mainEnv A R n (noneOffer y)] (shownV 1 flag) (noneMainPrice A.length n p q):=by
 let a:=extendO NoCalls 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p
 let o:=extendO a 9 (refEnv A R y n A.length Value.none 1) (truthV flag) q
 have ho:=extendO_ok (extendO_ok noCalls_ok hc) hr
 refine ⟨mainDef,mainBody,rfl,rfl,eval_sound ho _ 150 _ _ _ ?_⟩
 cases flag <;>
  simp [eval,args,mainBody,mainEnv,noneOffer,shownV,refEnv,signedRows,signedList,relList,lengthEvent,getEvent,primEvent,analyse,findArm,orderOf,order,truthV,h,hy,a,o,extendO_miss,extendO_hit,noneMainPrice,frontOps,pickCost,lenCost,Value.none,Value.empty,option] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega

theorem main_none_bad (A:List (List (Bool×Nat)))(R:List Nat)(n:Nat)(y:List (Bool×Nat))(h:R.length=A.length)(hy:y.length≠A.length)
 (p:Pair)(hc:Call program 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p):
 Call program 12 [mainEnv A R n (noneOffer y)] (truthV false) (noneBadPrice A.length n y.length p):=by
 let o:=extendO NoCalls 10 [signedRows A,.nat (n+1),.nat A.length] (truthV true) p
 have ho:=extendO_ok noCalls_ok hc
 refine ⟨mainDef,mainBody,rfl,rfl,eval_sound ho _ 150 _ _ _ ?_⟩
 by_cases hlt:y.length<A.length <;>
  simp [eval,args,mainBody,mainEnv,noneOffer,shownV,refEnv,signedRows,signedList,relList,lengthEvent,getEvent,primEvent,analyse,findArm,orderOf,order,truthV,h,hy,hlt,o,extendO_hit,noneBadPrice,frontOps,pickCost,lenCost] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega

#print axioms main_none
#print axioms main_none_bad
end LoomE4.Inequalities
